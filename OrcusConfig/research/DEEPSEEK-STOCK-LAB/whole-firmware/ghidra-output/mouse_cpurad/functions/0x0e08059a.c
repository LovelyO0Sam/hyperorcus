
undefined4 thunk_FUN_0e06e034(void)

{
  int *piVar1;
  char *pcVar2;
  int iVar3;
  char cVar4;
  undefined1 uVar5;
  undefined1 auStack_2c [2];
  byte bStack_2a;
  undefined4 uStack_28;
  undefined4 uStack_24;
  
  if (*DAT_0e06e0d0 != 1) {
    return 0;
  }
  iVar3 = FUN_0e06ea3c(5);
  if (iVar3 != 0) {
    thunk_FUN_23002e08(5);
  }
  iVar3 = thunk_FUN_23002dc0(5,auStack_2c);
  pcVar2 = DAT_0e06e0d4;
  if (iVar3 == 0) {
    FUN_0e08047c(DAT_0e06e0d0,0);
    return 1;
  }
  bStack_2a = bStack_2a & 0x3f;
  *(undefined4 *)DAT_0e06e0d4 = uStack_28;
  *(undefined4 *)(pcVar2 + 4) = uStack_24;
  if (bStack_2a == 5) {
    cVar4 = '\x03';
    *(undefined4 *)(pcVar2 + 1) = uStack_28;
    *(undefined4 *)(pcVar2 + 5) = uStack_24;
  }
  else {
    if (bStack_2a == 6) {
      if ((char)uStack_28 == '\x01') {
        uVar5 = 3;
      }
      else {
        if ((char)uStack_28 != '\x02') {
          return 1;
        }
        uVar5 = 2;
      }
      goto LAB_0e06e098;
    }
    if (bStack_2a != 4) {
      return 1;
    }
    *(undefined4 *)(pcVar2 + 1) = uStack_28;
    *(undefined4 *)(pcVar2 + 5) = uStack_24;
    cVar4 = '\x04';
  }
  uVar5 = 9;
  uStack_28._0_1_ = cVar4;
LAB_0e06e098:
  piVar1 = DAT_0e06e0d0;
  *pcVar2 = (char)uStack_28;
  FUN_0e08047c(piVar1,0);
  FUN_0e06eae8(DAT_0e06e0d4,uVar5);
  return 1;
}

