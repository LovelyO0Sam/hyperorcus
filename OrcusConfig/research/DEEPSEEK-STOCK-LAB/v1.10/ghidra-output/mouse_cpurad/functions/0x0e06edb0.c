
undefined4 FUN_0e06edb0(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  undefined1 *puVar1;
  int *piVar2;
  
  piVar2 = DAT_0e06edf0;
  if (param_1 == 0) {
    if (*DAT_0e06edf0 == DAT_0e06edf4) {
      piVar2 = DAT_0e06edf0 + 1;
      puVar1 = (undefined1 *)(param_2 + -1);
      do {
        piVar2 = (int *)((int)piVar2 + 1);
        puVar1 = puVar1 + 1;
        *puVar1 = *(undefined1 *)piVar2;
      } while (puVar1 != (undefined1 *)(param_2 + 0x2e));
    }
    else {
      FUN_0e0886b6(param_2,0,0x2f,DAT_0e06edf4,param_4);
    }
  }
  else {
    FUN_0e06eb74(0);
    *(char *)(param_2 + 0x2e) = (char)piVar2[1];
  }
  return 0x2f;
}

