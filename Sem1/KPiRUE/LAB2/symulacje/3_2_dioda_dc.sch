<Qucs Schematic 26.1.1>
<Properties>
  <View=0,0,900,620,1,0,0>
  <Grid=10,10,1>
  <DataSet=3_2_dioda_dc.dat>
  <DataDisplay=3_2_dioda_dc.dpl>
  <OpenDisplay=0>
</Properties>
<Symbol>
</Symbol>
<Components>
  <Vdc V1 1 180 200 18 -26 0 1 "0 V" 1>
  <Diode D1 1 380 200 15 -25 0 1 "1e-12 A" 1 "1.8" 1 "0 fF" 1 "0.5" 0 "0.7 V" 0 "0.5" 0 "0.0 fF" 1 "0.0" 0 "2.0" 0 "0.0 Ohm" 1 "0.0 ps" 0 "0" 0 "0.0" 0 "1.0" 0 "1.0" 0 "1000 V" 0 "1 mA" 0 "26.85" 0 "3.0" 0 "1.11" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "26.85" 0 "1.0" 0 "normal" 0>
  <GND * 1 180 270 0 0 0 0>
  <.DC DC1 1 150 330 0 32 0 0 "26.85" 1 "1e-9" 0 "1 fA" 0 "1e-10 V" 0 "no" 0 "150" 0 "no" 0 "none" 0 "CroutLU" 0>
  <.SW SW1 1 370 330 0 63 0 0 "DC1" 1 "lin" 1 "V1" 1 "-0.5" 1 "0.9" 1 "1401" 1 "false" 0>
  <INCLSCR Ustawienia 1 680 190 -26 18 0 0 ".TEMP 26.85\n.OPTIONS TNOM=26.85 GMIN=1e-16 RELTOL=1e-9 ABSTOL=1e-15 VNTOL=1e-10" 0 "" 0 "" 0>
  <NutmegEq Prad 1 680 300 -27 19 0 0 "SW1" 1 "id=-i(V1)" 1>
</Components>
<Wires>
  <180 120 380 120 "ud" 190 95 0 "">
  <180 120 180 170 "" 0 0 0 "">
  <380 120 380 170 "" 0 0 0 "">
  <180 230 180 270 "" 0 0 0 "">
  <380 230 380 270 "" 0 0 0 "">
  <180 270 380 270 "" 0 0 0 "">
</Wires>
<Diagrams>
</Diagrams>
<Paintings>
</Paintings>
