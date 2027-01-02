
undefined4 FUN_0e0bac5c(undefined1 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  undefined2 local_10;
  undefined2 local_e;
  undefined2 uStack_c;
  undefined1 local_a;
  undefined1 uStack_9;
  undefined4 uStack_8;
  
  uStack_9 = (undefined1)((uint)param_2 >> 0x18);
  if (*(char *)(DAT_0e0bac88 + 4) == '\0') {
    uVar1 = 1;
  }
  else {
    local_e = (undefined2)param_2;
    uStack_c = (undefined2)((uint)param_2 >> 0x10);
    local_10 = 0x901;
    local_a = param_1;
    uStack_8 = param_3;
    uVar1 = FUN_0e0c1db2(&local_10,7);
  }
  return uVar1;
}

