
undefined4 FUN_0e0c463c(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 extraout_r1;
  
  iVar1 = DAT_0e0c4670;
  iVar2 = FUN_0e0c2328(DAT_0e0c4670);
  if (iVar2 == 0) {
    uVar3 = 3;
  }
  else {
    FUN_0e0c45b8();
    uVar3 = DAT_0e0c4674;
    *(undefined1 *)(iVar1 + 0x189) = 0;
    *(undefined4 *)(iVar1 + 4) = 0x10000;
    FUN_0e0c233e(uVar3);
    FUN_0e0c233e(DAT_0e0c4678,1);
    uVar3 = extraout_r1;
  }
  return uVar3;
}

