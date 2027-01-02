
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_230079ee(int param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 unaff_r4;
  undefined2 unaff_r5;
  undefined4 in_stack_000000e4;
  
  *(undefined2 *)(param_1 * 0x10000000 + 8) = unaff_r5;
  _MasterStackPointer = 0;
  _Reset = param_3;
  _NMI = unaff_r4;
  _HardFault = 0;
  _UsageFault = 0;
  return in_stack_000000e4;
}

