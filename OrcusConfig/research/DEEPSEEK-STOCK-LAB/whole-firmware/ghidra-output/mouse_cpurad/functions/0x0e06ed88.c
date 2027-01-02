
undefined4 FUN_0e06ed88(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  undefined1 *puVar1;
  int *piVar2;
  
  piVar2 = DAT_0e06edc8;
  if (param_1 == 0) {
    if (*DAT_0e06edc8 == DAT_0e06edcc) {
      piVar2 = DAT_0e06edc8 + 1;
      puVar1 = (undefined1 *)(param_2 + -1);
      do {
        piVar2 = (int *)((int)piVar2 + 1);
        puVar1 = puVar1 + 1;
        *puVar1 = *(undefined1 *)piVar2;
      } while (puVar1 != (undefined1 *)(param_2 + 0x2e));
    }
    else {
      FUN_0e08864a(param_2,0,0x2f,DAT_0e06edcc,param_4);
    }
  }
  else {
    FUN_0e06eb4c(0);
    *(char *)(param_2 + 0x2e) = (char)piVar2[1];
  }
  return 0x2f;
}

