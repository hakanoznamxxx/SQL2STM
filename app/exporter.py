"""Portable app runtime XLSX exporter; SQL and every mapping value are literal cells."""
from io import BytesIO
from math import ceil
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from .analyzer import HEADERS

def make_xlsx(result):
    wb=Workbook(); ws=wb.active; ws.title="STM"
    ws.sheet_view.showGridLines=False
    wb._named_styles[0].font=Font(name="Helvetica Neue",size=10,color="172B4D")
    widths=[23,28,30,21,32,46,100,62]
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    def put(r,c,value,header=False,fill=None):
        v=str(value)
        if len(v)>32767: raise ValueError("Bir hücre Excel’in 32.767 karakter sınırını aşıyor.")
        cell=ws.cell(r,c,v)
        cell.data_type="s" # guard formula injection, keep exact text
        cell.font=Font(name="Helvetica Neue",size=10,bold=header,color="172B4D")
        cell.alignment=Alignment(vertical="top",wrap_text=True)
        if fill: cell.fill=PatternFill("solid",fgColor=fill)
        return cell
    for r,(k,v) in enumerate(zip(("TARGET TABLE NAME","TARGET LOAD METHOD","SQL QUERY"),(result["target"],result["load_method"],result["sql"])),1):
        put(r,1,k,True,"E8ECF1"); ws.merge_cells(start_row=r,start_column=2,end_row=r,end_column=8); put(r,2,v)
        ws.row_dimensions[r].height=22 if r<3 else min(409,max(68,14*(sum(ceil(len(x)/250) or 1 for x in v.splitlines())+1)))
    ws.row_dimensions[4].height=8
    for c,name in enumerate(HEADERS,1):
        cell=put(5,c,name,True,"E8ECF1")
        cell.border=Border(bottom=Side(style="thin",color="98ABC4"))
    ws.row_dimensions[5].height=23
    for r,row in enumerate(result["rows"],6):
        lines=1
        for c,key in enumerate(HEADERS,1):
            val=row[key];put(r,c,val,c==3,"F4F6F9" if r%2==0 else "FFFFFF")
            lines=max(lines,sum(max(1,ceil(len(part)/(widths[c-1]-2))) for part in val.split("\n")))
        ws.row_dimensions[r].height=min(409,max(17,15*lines+5))
    ws.auto_filter.ref=f"A5:H{5+len(result['rows'])}"
    ws.sheet_properties.pageSetUpPr.fitToPage=True
    ws.page_setup.orientation="landscape"; ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0
    ws.print_title_rows="5:5"
    out=BytesIO();wb.save(out);return out.getvalue()
