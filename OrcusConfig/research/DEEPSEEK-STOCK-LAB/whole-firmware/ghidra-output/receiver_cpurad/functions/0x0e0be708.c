
void FUN_0e0be708(int *param_1,undefined4 param_2,short param_3)

{
  ushort uVar1;
  
  uVar1 = *(ushort *)(param_1 + 1);
  *(ushort *)(param_1 + 1) = uVar1 + param_3;
  FUN_0e0c27fa(*param_1 + (uint)uVar1);
  return;
}

