
undefined4 FUN_0e081196(int *param_1)

{
  undefined4 *puVar1;
  
  puVar1 = *(undefined4 **)(*param_1 + 4);
  FUN_0e079080(puVar1,4);
  DataMemoryBarrier(0x1b);
  return *puVar1;
}

