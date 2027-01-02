
void FUN_0e07d1cc(int param_1)

{
  byte bVar1;
  int *piVar2;
  int iVar3;
  int iVar4;
  
  iVar4 = param_1 * 0x90 + DAT_0e07d230;
  iVar3 = param_1 * 0x14 + DAT_0e07d234;
  FUN_0e07dc08(iVar4,param_1 * 0x140 + DAT_0e07d238,0x140,DAT_0e07d23c,iVar3,0,0,0xf,1,0);
  bVar1 = *(byte *)(iVar4 + 0xd);
  *(char *)(iVar3 + 0x10) = (char)param_1;
  *(byte *)(iVar4 + 0xd) = bVar1 & 0xfb;
  *(int *)(iVar3 + 4) = DAT_0e07d240 + (param_1 + 1) * 0x800;
  piVar2 = DAT_0e07d244;
  *(int *)(iVar3 + 0xc) = iVar4;
  *piVar2 = *piVar2 + 1;
  return;
}

