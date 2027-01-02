
bool FUN_0e07f244(void)

{
  undefined4 uVar1;
  int iVar2;
  undefined1 unaff_r4;
  undefined4 uStack0000000c;
  
  uStack0000000c = 6;
  FUN_0e07dc50(DAT_0e07f2ec,DAT_0e07f2e8,0x400,DAT_0e07f2e4);
  FUN_0e0859ec(DAT_0e07f2ec,DAT_0e07f2f0);
  FUN_0e07e31c(DAT_0e07f2ec);
  FUN_0e087d88(DAT_0e07f2f4);
  iVar2 = FUN_0e07f078();
  if (iVar2 != 0) {
    *DAT_0e07f2f8 = 1;
    uVar1 = DAT_0e07f300;
    *DAT_0e07f2fc = unaff_r4;
    *DAT_0e07f304 = unaff_r4;
    FUN_0e087d88(uVar1);
    FUN_0e087d88(DAT_0e07f308);
    FUN_0e087d88(DAT_0e07f30c);
  }
  return iVar2 != 0;
}

