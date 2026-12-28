"""Oracle SQL AST traversal. Parser-derived evidence, not database execution."""
from dataclasses import dataclass, field
import re
from sqlglot import parse, exp
from sqlglot.optimizer.scope import traverse_scope, Scope
from sqlglot.errors import ParseError

HEADERS = ("TARGET SCHEMA", "TARGET TABLE", "TARGET COLUMN", "SOURCE SCHEMA",
           "SOURCE TABLE", "SOURCE COLUMN", "TRANSFORMATION RULE", "JOIN CONDITION")
NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_$#]*$")
SQL_LIMIT = 25000

def render(node):
    return node.sql(dialect="oracle", comments=False)

def unique(seq):
    return list(dict.fromkeys(seq))

@dataclass
class Evidence:
    sources: list = field(default_factory=list)
    joins: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    def add(self, other):
        for attr in ("sources","joins","notes","warnings"):
            setattr(self, attr, unique(getattr(self, attr)+getattr(other, attr)))
        return self

class Analyzer:
    def __init__(self, sql):
        if not isinstance(sql,str) or not sql.strip() or len(sql)>SQL_LIMIT:
            raise ValueError("1–25.000 karakter uzunluğunda bir SELECT sorgusu girin.")
        try:
            roots = [r for r in parse(sql, read="oracle") if r is not None]
        except ParseError as exc:
            detail = exc.errors[0] if exc.errors else {}
            line, col = detail.get("line"), detail.get("col")
            location = f" (satır {line}, sütun {col})" if line and col else ""
            token = detail.get("highlight")
            token_text = f" Sorunlu ifade: {token!r}." if token else ""
            raise ValueError(f"Oracle SQL sözdizimi hatası{location}.{token_text} Sorguyu kontrol edin.") from None
        if len(roots)!=1 or not isinstance(roots[0], exp.Select):
            raise ValueError("Yalnızca bir SELECT sorgusu desteklenir; WITH ifadesi kullanılabilir.")
        self.root=roots[0]
        if any(isinstance(x,(exp.DDL,exp.DML,exp.Command,exp.Into)) for x in self.root.walk()):
            raise ValueError("Yalnızca okuma amaçlı SELECT sözdizimi desteklenir. SQL çalıştırılmaz.")
        if any(isinstance(x, exp.SetOperation) for x in self.root.walk()):
            raise ValueError("UNION gibi küme işlemleri desteklenmiyor; manuel inceleme gerekiyor.")
        self.scopes=list(traverse_scope(self.root))
        self.scope_lookup={id(s.expression):s for s in self.scopes}
        self.root_scope=self.scope_lookup[id(self.root)]
        if any(isinstance(x, exp.Star) and not isinstance(x.parent, exp.Count)
               for x in self.root.walk()):
            raise ValueError("Kolon kataloğu olmadan SELECT * çözümlenemiyor. Kolonları tek tek belirtin.")
        if any(not isinstance(s.expression, exp.Select) for s in self.scopes):
            raise ValueError("İç içe sorgu biçimi desteklenmiyor.")
        self.by_scope = {id(s):{k.upper():v[1] for k,v in s.selected_sources.items()} for s in self.scopes}
    def locals(self,s):
        return self.by_scope[id(s)]
    def scope_for(self,node,s):
        parent=node
        while parent is not None:
            if id(parent) in self.scope_lookup:
                return self.scope_lookup[id(parent)]
            parent=parent.parent
        return s
    def clauses(self,s):
        out=[]
        for k in ("where","group","having"):
            if s.expression.args.get(k) is not None:
                out.append(render(s.expression.args[k]))
        if s.expression.args.get("distinct"):
            out.append("SELECT DISTINCT")
        return out
    def join_path(self,s,alias,visited=None):
        visited=set() if visited is None else visited
        if alias in visited:
            return [],[]
        visited.add(alias)
        joins=[]; related=[]
        for j in s.expression.args.get("joins",[]):
            j_alias=j.this.alias_or_name.upper()
            if j_alias!=alias: continue
            on=j.args.get("on")
            refs=unique(c.table.upper() for c in on.find_all(exp.Column) if c.table and c.table.upper()!=alias) if on else []
            for ref in refs:
                upstream,more=self.join_path(s,ref,visited)
                joins+=upstream
                related+=more+[ref]
            joins.append(render(j))
        return unique(joins),unique(related)
    def rel_rules(self,s,alias,seen=None):
        seen=set() if seen is None else seen
        src=self.locals(s).get(alias)
        if not isinstance(src,Scope) or id(src) in seen: return []
        seen.add(id(src))
        label=alias
        # The referenced CTE name is the selected source's original relation name.
        for key,(node,source) in s.selected_sources.items():
            if key.upper()==alias and isinstance(node,exp.Table): label=node.name.upper()
        notes=[]
        for p in src.expression.selects:
            if p.find(exp.Window):
                notes.append(f"{label}: {render(p)}")
        notes += [f"{label}: {x}" for x in self.clauses(src)]
        return unique(notes)
    def resolve(self,s,table,col,seen=None):
        seen=set() if seen is None else seen
        key=(id(s),table,col)
        if key in seen:
            return Evidence(warnings=[f"Özyinelemeli kolon bağımlılığı: {table}.{col}"])
        seen=seen|{key}
        local=self.locals(s)
        if not table:
            if len(local)==1: table=next(iter(local))
            elif len(local)>1:
                return Evidence(warnings=[f"Tablo alias’ı belirtilmeyen belirsiz kolon: {col}"])
            elif s.parent:
                return self.resolve(s.parent,table,col,seen)
            else:
                return Evidence(warnings=[f"Çözümlenemeyen kolon: {col}"])
        if table not in local:
            if s.parent: return self.resolve(s.parent,table,col,seen)
            return Evidence(warnings=[f"Bilinmeyen kaynak tablo alias’ı: {table}.{col}"])
        src=local[table]
        joins,related=self.join_path(s,table)
        # Subquery predicates are part of their expression, not outer JOIN CONDITION.
        ev=Evidence(joins=joins,notes=self.rel_rules(s,table))
        for r in related: ev.notes=unique(ev.notes+self.rel_rules(s,r))
        if isinstance(src, exp.Table):
            schema=src.db.upper() if src.db else "UNSPECIFIED"
            if src.catalog: schema=src.catalog.upper()+"."+schema
            if schema=="UNSPECIFIED":
                ev.warnings.append(f"Kaynak şema belirtilmemiş: {src.name.upper()}")
            ev.sources.append((schema,src.name.upper(),col))
            return ev
        if isinstance(src,Scope):
            if col=="*":
                for a in self.locals(src):
                    ev.add(self.resolve(src,a,"*",seen))
                return ev
            projs=[p for p in src.expression.selects if p.alias_or_name.upper()==col]
            if len(projs)!=1:
                ev.warnings.append(f"Alt sorguda çözümlenemeyen kolon: {table}.{col}")
                return ev
            p=projs[0].unalias()
            ev.add(self.expression(src,p,seen))
            if not isinstance(p,exp.Column): ev.notes.append(f"{table}.{col} := {render(p)}")
            return ev
        ev.warnings.append(f"Desteklenmeyen kaynak ilişkisi: {table}.{col}")
        return ev
    def expression(self,s,node,seen=None):
        ev=Evidence()
        for c in node.find_all(exp.Column):
            cs=self.scope_for(c,s)
            child=self.resolve(cs,c.table.upper(),c.name.upper(),seen)
            # correlated scalar/EXISTS joins remain inside original projection expression
            if cs is not s: child.joins=[]
            ev.add(child)
        # COUNT(*) / COUNT(constant) is row lineage, never fabricate a source column.
        for count in node.find_all(exp.Count):
            if isinstance(count.this,(exp.Star,exp.Literal)) and not count.find(exp.Column):
                cs=self.scope_for(count,s)
                for alias in self.locals(cs):
                    ev.add(self.resolve(cs,alias,"*",seen))
        return ev
    def analyze(self,target,method="NOT SPECIFIED"):
        target=target.strip().upper()
        parts=target.split(".")
        if len(parts)!=2 or not all(NAME.fullmatch(p) for p in parts):
            raise ValueError("Hedef tablo adı SCHEMA.TABLE biçiminde olmalıdır.")
        method=str(method or "NOT SPECIFIED").strip().upper()
        if method not in ("NOT SPECIFIED","INSERT","UPDATE","MERGE","TRUNCATE INSERT","FULL LOAD","INCREMENTAL","SCD TYPE 1","SCD TYPE 2"):
            raise ValueError("Desteklenen bir hedef yükleme yöntemi seçin.")
        schema,table=parts
        rows=[]; warnings=[]; facts=[]
        cols=[]
        for p in self.root.selects:
            col=p.alias_or_name.upper()
            if not isinstance(p,exp.Alias) and not isinstance(p,exp.Column):
                raise ValueError("SELECT içindeki her hesaplanan ifade için hedef kolon alias’ı belirtin.")
            if not col or col in cols:
                raise ValueError("Her SELECT kolonu benzersiz bir hedef kolon adına sahip olmalıdır.")
            cols.append(col)
            node=p.unalias()
            ev=self.expression(self.root_scope,node)
            if node.find(exp.AggFunc):
                ev.joins=unique([render(j) for j in self.root.args.get("joins",[])]+ev.joins)
            # Stable physical order; base-table evidence before lookup tables.
            order={t.name.upper():i for i,t in enumerate(self.root.find_all(exp.Table))}
            ev.sources=sorted(unique(ev.sources), key=lambda item:order.get(item[1],999))
            # A root-level aggregate with GROUP BY / HAVING changes evaluation grain.
            notes=list(ev.notes)
            root_clauses=self.clauses(self.root_scope)
            for clause in root_clauses:
                if clause.startswith(("GROUP BY","HAVING","SELECT DISTINCT")):
                    notes.append(clause)
            pure=isinstance(node,exp.Column)
            rule="Direct Mapping" if pure else render(node)
            if notes: rule+="\n"+"\n".join(unique(notes))
            if ev.warnings:
                warnings += [f"{col}: {m}" for m in unique(ev.warnings)]
                rule+="\n[İNCELEME GEREKLİ] "+"; ".join(unique(ev.warnings))
            schemas=unique(x[0] for x in ev.sources)
            tables=unique(x[1] for x in ev.sources)
            full_tables=unique((x[0],x[1]) for x in ev.sources)
            source_table="; ".join(t for _,t in full_tables) if len(schemas)<=1 else "; ".join(f"{sc}.{t}" for sc,t in full_tables)
            if len(full_tables)==1:
                source_col=", ".join(unique(x[2] for x in ev.sources))
            else:
                source_col=";\n".join(f"{t if len(schemas)==1 else sc+'.'+t}."+ ", ".join(x[2] for x in ev.sources if x[:2]==(sc,t)) for sc,t in full_tables)
            nodata="UNRESOLVED" if ev.warnings and not ev.sources else "-"
            row=dict(zip(HEADERS,[schema,table,col,"; ".join(schemas) or nodata,source_table or nodata,
                                   source_col or nodata,rule,"\n".join(unique(ev.joins)) or "-"]))
            rows.append(row)
            facts.append({"target":col,"sources":[list(x) for x in ev.sources],"joins":unique(ev.joins),
                          "expression":render(node),"context":unique(notes),"warnings":unique(ev.warnings)})
        return {"target":target,"load_method":method,"rows":rows,"facts":facts,
                "warnings":unique(warnings),"filters":unique(x for s in self.scopes for x in self.clauses(s)),
                "joins":unique(render(j) for s in self.scopes for j in s.expression.args.get("joins",[])),
                "aggregate":bool(self.root.find(exp.AggFunc))}
