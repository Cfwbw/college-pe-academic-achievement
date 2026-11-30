* Raw Cronbach's alpha on the reviewed workbook.
* Set the SPSS working directory to the folder containing the workbook.
* The range includes the item headers and all 370 cases.
GET DATA
  /TYPE=XLSX
  /FILE='analysis_dataset.xlsx'
  /SHEET=INDEX 1
  /CELLRANGE=RANGE 'A1:AY371'
  /READNAMES=ON.
EXECUTE.

* Course-specific self-efficacy (SE).
RELIABILITY
  /VARIABLES=S1 S2 S3 S4 S5 S6 S7 S8
  /SCALE('ALL VARIABLES') ALL
  /MODEL=ALPHA.

* Physical self-concept (PSC), using the item directions stored in the file.
RELIABILITY
  /VARIABLES=P1 P2 P3 P4 P5 P6 P7 P8 P9 P10 P11 P12 P13 P14 P15 P16 P17 P18 P19 P20 P21 P22 P23 P24
    P25 P26 P27 P28 P29 P30 P31 P32 P33 P34 P35 P36 P37 P38 P39 P40
  /SCALE('ALL VARIABLES') ALL
  /MODEL=ALPHA.

* Extracurricular physical activity (EPA).
RELIABILITY
  /VARIABLES=EPA1 EPA2 EPA3
  /SCALE('ALL VARIABLES') ALL
  /MODEL=ALPHA.
