
void FUN_0e0be58a(int *param_1,undefined4 param_2)

{
  undefined4 *puVar1;
  
  puVar1 = *(undefined4 **)(*param_1 + 4);
  *puVar1 = param_2;
  DataMemoryBarrier(0x1b);
  FUN_0e0b8400(puVar1,4);
  return;
}

