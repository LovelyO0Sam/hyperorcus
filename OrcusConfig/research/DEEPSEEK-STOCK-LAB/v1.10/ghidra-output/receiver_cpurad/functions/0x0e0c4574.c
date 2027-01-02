
void FUN_0e0c4574(undefined4 param_1)

{
  int iVar1;
  
  iVar1 = _FUN_0e0c458c;
  *(uint *)(_FUN_0e0c458c + 0x70c) = *(uint *)(_FUN_0e0c458c + 0x70c) & 0x7fffffff;
  *(undefined4 *)(iVar1 + 0x708) = param_1;
  *(undefined4 *)(iVar1 + 0x7c) = 1;
  return;
}

