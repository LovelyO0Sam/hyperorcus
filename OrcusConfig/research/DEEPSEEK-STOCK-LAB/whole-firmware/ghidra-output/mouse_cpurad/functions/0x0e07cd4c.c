
void FUN_0e07cd4c(void)

{
  undefined4 uVar1;
  int *piVar2;
  
  FUN_0e085e3c(DAT_0e07cd84,1);
  uVar1 = *DAT_0e07cd88;
  *DAT_0e07cd88 = 1;
  if (*(int *)(DAT_0e07cd8c + 0x20) != 0) {
    FUN_0e07da7c(DAT_0e07cd90,uVar1);
  }
  for (piVar2 = (int *)*DAT_0e07cd94; piVar2 != (int *)0x0; piVar2 = (int *)*piVar2) {
    (*(code *)piVar2[1])();
  }
  return;
}

