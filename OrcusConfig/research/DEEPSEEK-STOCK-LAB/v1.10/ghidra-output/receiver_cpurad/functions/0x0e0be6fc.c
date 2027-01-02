
int FUN_0e0be6fc(int *param_1,short param_2)

{
  ushort uVar1;
  
  uVar1 = *(ushort *)(param_1 + 1);
  *(ushort *)(param_1 + 1) = param_2 + uVar1;
  return *param_1 + (uint)uVar1;
}

