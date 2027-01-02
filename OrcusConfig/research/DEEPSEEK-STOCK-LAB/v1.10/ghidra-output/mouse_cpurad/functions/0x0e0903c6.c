
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e0903c6(uint param_1)

{
  undefined4 in_stack_000000e4;
  
  _MasterStackPointer = 0;
  _Reset = param_1 >> 4;
  _NMI = param_1 >> 4;
  _HardFault = 0;
  _UsageFault = 0;
  return in_stack_000000e4;
}

