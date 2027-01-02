
void FUN_0e03f33c(void)

{
  undefined4 uVar1;
  int *piVar2;
  
  FUN_0e042faa(DAT_0e03f374,1);
  uVar1 = *DAT_0e03f378;
  *DAT_0e03f378 = 1;
  if (*(int *)(DAT_0e03f37c + 0x20) != 0) {
    FUN_0e03fe24(DAT_0e03f380,uVar1);
  }
  for (piVar2 = (int *)*DAT_0e03f384; piVar2 != (int *)0x0; piVar2 = (int *)*piVar2) {
    (*(code *)piVar2[1])();
  }
  return;
}

