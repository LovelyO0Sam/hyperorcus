
void FUN_0e0b3cb0(void)

{
  int iVar1;
  
  iVar1 = DAT_0e0b3ce0;
  *(undefined4 *)(DAT_0e0b3ce0 + 0x400) = 0;
  *(undefined4 *)(iVar1 + 0x490) = 0xffffffff;
  *(undefined4 *)(iVar1 + 0x220) = 0;
  *(undefined4 *)(iVar1 + 0x10) = 1;
  do {
  } while (*(int *)(iVar1 + 0x220) == 0);
  *(undefined4 *)(iVar1 + 0x220) = 0;
  return;
}

