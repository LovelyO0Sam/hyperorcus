
void FUN_0e08bd40(undefined4 param_1)

{
  int iVar1;
  
  iVar1 = DAT_0e08bd58;
  *(uint *)(DAT_0e08bd58 + 0x70c) = *(uint *)(DAT_0e08bd58 + 0x70c) & 0x7fffffff;
  *(undefined4 *)(iVar1 + 0x708) = param_1;
  *(undefined4 *)(iVar1 + 0x7c) = 1;
  return;
}

