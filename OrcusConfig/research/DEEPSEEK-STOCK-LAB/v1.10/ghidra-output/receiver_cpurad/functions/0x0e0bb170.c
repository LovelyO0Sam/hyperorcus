
void FUN_0e0bb170(int param_1)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  
  iVar4 = param_1 * 0x90 + DAT_0e0bb1c4;
  iVar3 = param_1 * 0x14 + DAT_0e0bb1c8;
  FUN_0e0bbb60(iVar4,param_1 * 0x140 + DAT_0e0bb1cc,0x140,DAT_0e0bb1d0,iVar3,0,0,0xf,1,0);
  bVar1 = *(byte *)(iVar4 + 0xd);
  *(char *)(iVar3 + 0x10) = (char)param_1;
  *(byte *)(iVar4 + 0xd) = bVar1 & 0xfb;
  iVar2 = DAT_0e0bb1d4 + (param_1 + 1) * 0x800;
  *(int *)(iVar3 + 0xc) = iVar4;
  *(int *)(iVar3 + 4) = iVar2;
  return;
}

