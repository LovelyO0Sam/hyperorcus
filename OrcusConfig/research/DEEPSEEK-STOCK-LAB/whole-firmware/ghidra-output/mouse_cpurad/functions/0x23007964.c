
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined8 FUN_23007964(int param_1)

{
  undefined2 unaff_r5;
  undefined4 unaff_r6;
  undefined4 in_stack_00000004;
  int in_stack_000003c4;
  
  *(undefined2 *)(param_1 * 0x10000000 + 8) = unaff_r5;
  _MasterStackPointer = 0;
  _Reset = 0;
  _NMI = 0;
  _HardFault = 0;
  _MemManage = unaff_r6;
  uRam00000016 = 0x8354;
  return CONCAT44(in_stack_000003c4 >> 0xb,in_stack_00000004);
}

