
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_0e09037a(uint param_1)

{
  undefined2 unaff_r5;
  undefined4 in_stack_000000e4;
  
  *(undefined2 *)((param_1 >> 4) * 2 + 8) = unaff_r5;
  _Reset = (param_1 >> 4 & 0x7ffffff) << 1;
  _MasterStackPointer = 0;
  _NMI = _Reset;
  _HardFault = 0;
  _UsageFault = 0;
  return in_stack_000000e4;
}

