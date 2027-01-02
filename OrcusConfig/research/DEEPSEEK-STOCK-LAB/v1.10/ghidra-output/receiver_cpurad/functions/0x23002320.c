
undefined4 FUN_23002320(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 extraout_r1;
  
  iVar1 = DAT_23002354;
  iVar2 = func_0x2300000c(DAT_23002354);
  if (iVar2 == 0) {
    uVar3 = 3;
  }
  else {
    FUN_2300229c();
    uVar3 = DAT_23002358;
    *(undefined1 *)(iVar1 + 0x189) = 0;
    *(undefined4 *)(iVar1 + 4) = 0x10000;
    func_0x23000022(uVar3);
    func_0x23000022(DAT_2300235c,1);
    uVar3 = extraout_r1;
  }
  return uVar3;
}

