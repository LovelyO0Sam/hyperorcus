
undefined4 FUN_0e077470(void)

{
  uint uVar1;
  uint uVar2;
  uint uVar3;
  
  FUN_0e07dc50(DAT_0e0774ec,DAT_0e0774e8,0x400,DAT_0e0774e4,0,0,0,0xfffffff8,0);
  FUN_0e0859ec(DAT_0e0774ec,DAT_0e0774f0);
  uVar3 = DAT_0e0774f8;
  for (uVar2 = DAT_0e0774f4; uVar1 = DAT_0e077500, uVar2 < uVar3; uVar2 = uVar2 + 0x18) {
    *(undefined4 *)(uVar2 + 0x14) = 0;
  }
  for (uVar3 = DAT_0e0774fc; uVar3 < uVar1; uVar3 = uVar3 + 0x18) {
    *(undefined4 *)(uVar3 + 0x14) = 0;
  }
  return 0;
}

