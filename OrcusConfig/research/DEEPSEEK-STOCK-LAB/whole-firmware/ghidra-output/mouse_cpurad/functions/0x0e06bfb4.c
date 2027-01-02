
char FUN_0e06bfb4(uint param_1,int param_2)

{
  int iVar1;
  char cVar2;
  char *pcVar3;
  char cVar4;
  
  pcVar3 = DAT_0e06c0c4;
  if ((*DAT_0e06c0bc == param_1) &&
     (cVar4 = *(char *)((uint)*(byte *)(DAT_0e06c0c0 + 4) * 0xe9 + DAT_0e06c0c0 + 0xf),
     cVar4 != '\0')) {
    iVar1 = FUN_0e06ffc8();
    pcVar3 = DAT_0e06c0c4;
    if (iVar1 != 1) {
      return '\0';
    }
    if (param_2 != 1) {
      return '\0';
    }
    if (*DAT_0e06c0c4 == '\0') {
      *DAT_0e06c0c4 = '\x01';
      pcVar3[1] = '\x04';
      FUN_0e06afb4(3000);
    }
    else {
      cVar4 = '\0';
    }
    goto LAB_0e06bff4;
  }
  if ((*DAT_0e06c0c8 == param_1) &&
     (cVar4 = *(char *)((uint)*(byte *)(DAT_0e06c0c0 + 4) * 0xe9 + DAT_0e06c0c0 + 0xf),
     cVar4 != '\0')) {
    if (param_2 != 1) {
      return '\0';
    }
    iVar1 = FUN_0e06ffc8();
    if ((iVar1 != 0) || (*DAT_0e06c0cc == '\0')) {
      iVar1 = FUN_0e06ffc8();
      if (iVar1 != 1) {
        return '\0';
      }
      iVar1 = thunk_FUN_23003f48();
      if (iVar1 != 8) {
        return '\0';
      }
    }
    pcVar3 = DAT_0e06c0c4;
    if (*DAT_0e06c0c4 != '\0') goto LAB_0e06c02a;
    *DAT_0e06c0c4 = '\x01';
    cVar2 = '\x03';
LAB_0e06c046:
    pcVar3[1] = cVar2;
LAB_0e06c070:
    FUN_0e06afb4(2000);
  }
  else {
    if ((*DAT_0e06c0d0 == param_1) &&
       (cVar4 = *(char *)((uint)*(byte *)(DAT_0e06c0c0 + 4) * 0xe9 + DAT_0e06c0c0 + 0xf),
       cVar4 != '\0')) {
      if (param_2 != 1) {
        return '\0';
      }
      if (*DAT_0e06c0c4 == '\0') {
        *DAT_0e06c0c4 = '\x01';
        pcVar3[1] = '\x01';
        goto LAB_0e06c070;
      }
    }
    else {
      if ((*DAT_0e06c0d4 != param_1) ||
         (cVar4 = *(char *)((uint)*(byte *)(DAT_0e06c0c0 + 4) * 0xe9 + DAT_0e06c0c0 + 0xf),
         cVar4 == '\0')) {
        if (*DAT_0e06c0c4 != '\0') {
          *DAT_0e06c0c4 = '\0';
          FUN_0e06bf98();
        }
        return '\0';
      }
      if (param_2 != 1) {
        return '\0';
      }
      if (*DAT_0e06c0c4 == '\0') {
        cVar2 = '\x02';
        *DAT_0e06c0c4 = '\x01';
        goto LAB_0e06c046;
      }
    }
LAB_0e06c02a:
    cVar4 = '\0';
  }
  iVar1 = FUN_0e06ffc8();
  if (iVar1 != 1) {
    return cVar4;
  }
LAB_0e06bff4:
  FUN_0e06d678();
  return cVar4;
}

