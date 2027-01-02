
void FUN_0e07cd84(void)

{
  undefined4 uVar1;
  int *piVar2;
  
  FUN_0e085ea8(DAT_0e07cdbc,1);
  uVar1 = *DAT_0e07cdc0;
  *DAT_0e07cdc0 = 1;
  if (*(int *)(DAT_0e07cdc4 + 0x20) != 0) {
    FUN_0e07dab4(DAT_0e07cdc8,uVar1);
  }
  for (piVar2 = (int *)*DAT_0e07cdcc; piVar2 != (int *)0x0; piVar2 = (int *)*piVar2) {
    (*(code *)piVar2[1])();
  }
  return;
}

