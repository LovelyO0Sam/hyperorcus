
void FUN_0e08504e(int *param_1)

{
  short sVar1;
  int iVar2;
  
  iVar2 = *param_1;
  sVar1 = FUN_0e07a714((char)param_1[1]);
  iVar2 = iVar2 + sVar1 * 4;
  *(uint *)(iVar2 + 0x510) = *(uint *)(iVar2 + 0x510) & 0xfffffffc;
  return;
}

