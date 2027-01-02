
void FUN_0e0baeb0(void)

{
  undefined4 uVar1;
  int *piVar2;
  
  FUN_0e0c279a(DAT_0e0baee8,1);
  uVar1 = *DAT_0e0baeec;
  *DAT_0e0baeec = 1;
  if (*(int *)(DAT_0e0baef0 + 0x20) != 0) {
    FUN_0e0bba0c(DAT_0e0baef4,uVar1);
  }
  for (piVar2 = (int *)*DAT_0e0baef8; piVar2 != (int *)0x0; piVar2 = (int *)*piVar2) {
    (*(code *)piVar2[1])();
  }
  return;
}

