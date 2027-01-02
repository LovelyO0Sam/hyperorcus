
undefined4 FUN_0e077498(void)

{
  uint uVar1;
  uint uVar2;
  uint uVar3;
  
  FUN_0e07dc88(DAT_0e077514,DAT_0e077510,0x400,DAT_0e07750c,0,0,0,0xfffffff8,0);
  FUN_0e085a58(DAT_0e077514,DAT_0e077518);
  uVar3 = DAT_0e077520;
  for (uVar2 = DAT_0e07751c; uVar1 = DAT_0e077528, uVar2 < uVar3; uVar2 = uVar2 + 0x18) {
    *(undefined4 *)(uVar2 + 0x14) = 0;
  }
  for (uVar3 = DAT_0e077524; uVar3 < uVar1; uVar3 = uVar3 + 0x18) {
    *(undefined4 *)(uVar3 + 0x14) = 0;
  }
  return 0;
}

