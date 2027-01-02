
void FUN_23003338(undefined4 param_1)

{
  int iVar1;
  
  iVar1 = DAT_23003350;
  *(uint *)(DAT_23003350 + 0x70c) = *(uint *)(DAT_23003350 + 0x70c) & 0x7fffffff;
  *(undefined4 *)(iVar1 + 0x708) = param_1;
  *(undefined4 *)(iVar1 + 0x7c) = 1;
  return;
}

