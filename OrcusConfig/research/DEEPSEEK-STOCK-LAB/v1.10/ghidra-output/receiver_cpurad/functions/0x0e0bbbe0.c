
int FUN_0e0bbbe0(int param_1)

{
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 in_stack_0000000c;
  undefined4 in_stack_00000010;
  int in_stack_00000018;
  int in_stack_0000001c;
  undefined4 uVar1;
  
  uVar1 = 0;
  FUN_0e0bbb60();
  if (in_stack_0000001c != -1 || in_stack_00000018 != -1) {
    if (in_stack_0000001c == 0 && in_stack_00000018 == 0) {
      FUN_0e0bc2ac(param_1);
    }
    else {
      FUN_0e0bc600(param_1 + 0x18,DAT_0e0bbc34,in_stack_00000018,in_stack_0000001c,in_stack_00000000
                   ,in_stack_00000004,in_stack_00000008,in_stack_0000000c,in_stack_00000010,uVar1);
    }
  }
  return param_1;
}

