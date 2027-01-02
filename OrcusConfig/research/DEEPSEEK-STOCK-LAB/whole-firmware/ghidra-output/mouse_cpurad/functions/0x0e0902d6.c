
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined8 FUN_0e0902d6(uint param_1)

{
  undefined4 unaff_r6;
  undefined4 in_stack_00000004;
  int in_stack_000003c4;
  
  _Reset = param_1 >> 4;
  _MasterStackPointer = 0;
  _NMI = 0;
  _HardFault = _Reset;
  _MemManage = unaff_r6;
  *(undefined2 *)(_Reset + 0x16) = 0xc6c;
  return CONCAT44(in_stack_000003c4 >> 0xb,in_stack_00000004);
}

