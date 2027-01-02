
void FUN_0e0814c6(int *param_1,undefined4 param_2)

{
  ushort uVar1;
  undefined1 *puVar2;
  
  uVar1 = *(ushort *)(param_1 + 1);
  *(ushort *)(param_1 + 1) = uVar1 + 4;
  puVar2 = (undefined1 *)(*param_1 + (uint)uVar1);
  *puVar2 = (char)param_2;
  puVar2[2] = (char)((uint)param_2 >> 0x10);
  puVar2[1] = (char)((uint)param_2 >> 8);
  puVar2[3] = (char)((uint)param_2 >> 0x18);
  return;
}

