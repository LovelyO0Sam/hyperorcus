
undefined4 FUN_0e0b8640(int param_1,undefined4 param_2,undefined4 *param_3)

{
  char cVar1;
  uint uVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  
  uVar2 = FUN_0e0c162c(*(undefined4 *)(param_1 + 4));
  if ((int)uVar2 < 0) {
LAB_0e0b866e:
    uVar3 = 0xffffffea;
  }
  else {
    cVar1 = *(char *)(DAT_0e0b8674 + (uVar2 & 0xff) * 4 + 2);
    if (cVar1 == '\0') {
      uVar4 = 200;
    }
    else {
      if (cVar1 != '\x02') goto LAB_0e0b866e;
      uVar4 = *(undefined4 *)(*(int *)(param_1 + 0x10) + 0x78);
    }
    uVar3 = 0;
    *param_3 = uVar4;
  }
  return uVar3;
}

