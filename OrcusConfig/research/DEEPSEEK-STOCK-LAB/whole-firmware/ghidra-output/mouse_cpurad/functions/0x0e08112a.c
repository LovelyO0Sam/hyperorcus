
undefined4 FUN_0e08112a(int *param_1)

{
  undefined4 *puVar1;
  
  puVar1 = *(undefined4 **)(*param_1 + 4);
  FUN_0e079058(puVar1,4);
  DataMemoryBarrier(0x1b);
  return *puVar1;
}

