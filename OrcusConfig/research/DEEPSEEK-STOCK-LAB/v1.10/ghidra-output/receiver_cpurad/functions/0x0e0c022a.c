
void FUN_0e0c022a(int param_1,uint param_2,int param_3)

{
  int iVar1;
  uint uVar2;
  
  uVar2 = param_2 & 0x7f;
  if ((param_2 & 0x80) == 0) {
    uVar2 = uVar2 + 0x10;
  }
  iVar1 = *(int *)(param_1 + 0x10);
  if (param_3 == 0) {
    uVar2 = *(uint *)(iVar1 + 0x81c) & ~(1 << uVar2);
  }
  else {
    uVar2 = 1 << uVar2 | *(uint *)(iVar1 + 0x81c);
  }
  *(uint *)(iVar1 + 0x81c) = uVar2;
  return;
}

