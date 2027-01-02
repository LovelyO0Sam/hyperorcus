
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e081dee(int param_1,int param_2,uint param_3)

{
  code *pcVar1;
  int *piVar2;
  
  if (param_2 == 0) {
    piVar2 = (int *)(param_1 + 0x58);
  }
  else {
    if (param_2 != 1) {
                    /* WARNING: Does not return */
      pcVar1 = (code *)software_udf(0xff,0xe081df8);
      (*pcVar1)();
    }
    piVar2 = (int *)(param_1 + 0x60);
  }
  piVar2 = (int *)*piVar2;
  if (piVar2 != (int *)0x0) {
    while (*(byte *)(piVar2[1] + 5) != param_3) {
      piVar2 = (int *)*piVar2;
      if (piVar2 == (int *)0x0) {
        return;
      }
    }
  }
  return;
}

