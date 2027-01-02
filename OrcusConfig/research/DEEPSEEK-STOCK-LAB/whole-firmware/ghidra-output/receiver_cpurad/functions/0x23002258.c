
void FUN_23002258(undefined4 param_1)

{
  int iVar1;
  
  iVar1 = _FUN_23002270;
  *(uint *)(_FUN_23002270 + 0x70c) = *(uint *)(_FUN_23002270 + 0x70c) & 0x7fffffff;
  *(undefined4 *)(iVar1 + 0x708) = param_1;
  *(undefined4 *)(iVar1 + 0x7c) = 1;
  return;
}

