
void FUN_0e0c1ce0(int *param_1,uint param_2,undefined4 param_3,uint param_4,char param_5)

{
  int iVar1;
  
  *(uint *)(*param_1 + 0x200) = *(uint *)(*param_1 + 0x200) & ~(0x10001 << (param_2 & 0xff));
  *(uint *)(*param_1 + 0x200) = *(uint *)(*param_1 + 0x200) | param_4;
  iVar1 = 0x10000 << (param_2 & 0xff);
  if (param_5 == '\0') {
    *(int *)(*param_1 + 0x308) = iVar1;
  }
  else {
    *(undefined4 *)(*param_1 + param_2 * 4 + 0x140) = 0;
    *(int *)(*param_1 + 0x304) = iVar1;
  }
  *(undefined4 *)(*param_1 + (param_2 + 0x150) * 4) = param_3;
  return;
}

