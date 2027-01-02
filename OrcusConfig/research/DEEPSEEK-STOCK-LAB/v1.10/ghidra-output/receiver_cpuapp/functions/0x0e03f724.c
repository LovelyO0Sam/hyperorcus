
void FUN_0e03f724(int param_1)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  
  iVar4 = param_1 * 0x90 + DAT_0e03f778;
  iVar3 = param_1 * 0x14 + DAT_0e03f77c;
  FUN_0e03feb0(iVar4,param_1 * 0x140 + DAT_0e03f780,0x140,DAT_0e03f784,iVar3,0,0,0xf,1,0);
  bVar1 = *(byte *)(iVar4 + 0xd);
  *(char *)(iVar3 + 0x10) = (char)param_1;
  *(byte *)(iVar4 + 0xd) = bVar1 & 0xfb;
  iVar2 = DAT_0e03f788 + (param_1 + 1) * 0x800;
  *(int *)(iVar3 + 0xc) = iVar4;
  *(int *)(iVar3 + 4) = iVar2;
  return;
}

