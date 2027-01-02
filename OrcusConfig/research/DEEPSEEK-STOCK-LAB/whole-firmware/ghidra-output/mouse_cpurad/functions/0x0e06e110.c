
void FUN_0e06e110(void)

{
  char *pcVar1;
  int iVar2;
  undefined1 uVar3;
  char *pcVar4;
  char cVar5;
  undefined1 auStack_24 [2];
  byte local_22;
  undefined4 local_20;
  undefined4 uStack_1c;
  char acStack_18 [16];
  
  if (*DAT_0e06e18c == '\0') {
    return;
  }
  iVar2 = thunk_FUN_23002dc0(5,auStack_24);
  pcVar1 = DAT_0e06e194;
  pcVar4 = DAT_0e06e190;
  if (iVar2 == 0) {
    return;
  }
  local_22 = local_22 & 0x3f;
  if (local_22 == 5) {
    cVar5 = '\x03';
    *(undefined4 *)DAT_0e06e194 = local_20;
    *(undefined4 *)(pcVar1 + 4) = uStack_1c;
    pcVar4 = pcVar1;
  }
  else {
    if (local_22 == 6) {
      if ((char)local_20 == '\x01') {
        DAT_0e06e190[1] = local_20._1_1_;
        pcVar4[2] = local_20._2_1_;
        uVar3 = 3;
      }
      else {
        if ((char)local_20 != '\x02') {
          return;
        }
        DAT_0e06e190[1] = local_20._1_1_;
        uVar3 = 2;
      }
      goto LAB_0e06e156;
    }
    if (local_22 != 4) {
      return;
    }
    *(undefined4 *)(DAT_0e06e190 + 1) = local_20;
    *(undefined4 *)(pcVar4 + 5) = uStack_1c;
    cVar5 = '\x04';
    pcVar4 = acStack_18;
  }
  uVar3 = 9;
  local_20._0_1_ = cVar5;
LAB_0e06e156:
  pcVar1 = DAT_0e06e190;
  *DAT_0e06e190 = (char)local_20;
  FUN_0e06eae8(pcVar1,uVar3,pcVar4);
  return;
}

