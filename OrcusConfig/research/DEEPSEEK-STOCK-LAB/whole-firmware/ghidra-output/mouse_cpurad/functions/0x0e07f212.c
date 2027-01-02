
bool FUN_0e07f212(void)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 uStack00000000;
  undefined4 uStack00000004;
  undefined4 uStack00000008;
  undefined4 uStack0000000c;
  undefined4 uStack00000010;
  undefined4 uStack00000018;
  undefined4 uStack0000001c;
  
  uStack0000000c = 7;
  uStack00000010 = 0;
  uStack00000018 = 0;
  uStack0000001c = 0;
  uStack00000004 = 0;
  uStack00000008 = 0;
  uStack00000000 = 0;
  FUN_0e07dc50(DAT_0e07f2dc,DAT_0e07f2d8,0x400,DAT_0e07f2d4);
  FUN_0e0859ec(DAT_0e07f2dc,DAT_0e07f2e0);
  FUN_0e07e31c(DAT_0e07f2dc);
  uStack00000008 = 0;
  uStack0000000c = 6;
  uStack00000018 = 0;
  uStack0000001c = 0;
  uStack00000000 = 0;
  uStack00000004 = 0;
  uStack00000010 = 0;
  FUN_0e07dc50(DAT_0e07f2ec,DAT_0e07f2e8,0x400,DAT_0e07f2e4);
  FUN_0e0859ec(DAT_0e07f2ec,DAT_0e07f2f0);
  FUN_0e07e31c(DAT_0e07f2ec);
  FUN_0e087d88(DAT_0e07f2f4,0);
  iVar2 = FUN_0e07f078();
  if (iVar2 != 0) {
    *DAT_0e07f2f8 = 1;
    uVar1 = DAT_0e07f300;
    *DAT_0e07f2fc = 0;
    *DAT_0e07f304 = 0;
    FUN_0e087d88(uVar1,0);
    FUN_0e087d88(DAT_0e07f308);
    FUN_0e087d88(DAT_0e07f30c);
  }
  return iVar2 != 0;
}

