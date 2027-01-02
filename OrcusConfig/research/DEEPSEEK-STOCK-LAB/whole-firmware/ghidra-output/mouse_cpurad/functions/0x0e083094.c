
void FUN_0e083094(int param_1,uint param_2)

{
  int iVar1;
  
  iVar1 = *(int *)(param_1 + 0x10);
  *(uint *)(iVar1 + 0x10) = (param_2 & 0x1f) << 6 | 0x20;
  do {
  } while (*(int *)(iVar1 + 0x10) << 0x1a < 0);
  return;
}

