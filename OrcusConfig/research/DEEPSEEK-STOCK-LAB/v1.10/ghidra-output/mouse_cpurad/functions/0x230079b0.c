
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_230079b0(uint param_1)

{
  undefined2 unaff_r5;
  undefined4 in_stack_000000e4;
  
  *(undefined2 *)(param_1 + 8) = unaff_r5;
  _MasterStackPointer = 0;
  _Reset = param_1 & 0xfffffff;
  _NMI = param_1 & 0xfffffff;
  _HardFault = 0;
  _UsageFault = 0;
  return in_stack_000000e4;
}

