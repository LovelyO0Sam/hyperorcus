
void FUN_0e0733d4(undefined4 param_1,char *param_2)

{
  char cVar1;
  char *pcVar2;
  char *pcVar3;
  int iVar4;
  undefined4 uVar5;
  char cVar6;
  
  pcVar2 = DAT_0e0734e0;
  cVar1 = *param_2;
  cVar6 = *DAT_0e0734e0;
  switch(cVar1) {
  case '\0':
    cVar6 = '\x01';
    break;
  case '\x01':
    cVar6 = '\0';
    break;
  case '\x02':
    if (cVar6 == '\x03') {
      cVar6 = *DAT_0e0734e8;
      FUN_0e06df6c();
    }
    break;
  case '\x03':
    *DAT_0e0734e8 = cVar6;
    cVar6 = cVar1;
    break;
  case '\x04':
    if (cVar6 != '\0') {
      cVar6 = '\x01';
    }
    break;
  case '\x05':
    cVar6 = '\x02';
  }
  pcVar3 = DAT_0e0734ec;
  if (*param_2 == '\0') {
    if ((*DAT_0e0734ec == '\0') && (iVar4 = FUN_0e0817c6(*DAT_0e0734f0), iVar4 != -0x74)) {
      if (iVar4 != 0) {
        return;
      }
      *pcVar3 = '\x01';
    }
  }
  else if ((*param_2 == '\x01') && (*DAT_0e0734ec != '\0')) {
    iVar4 = FUN_0e081822(*DAT_0e0734f0);
    if (iVar4 != 0) {
      return;
    }
    *pcVar3 = '\0';
  }
  cVar1 = *pcVar2;
  if (cVar6 != cVar1) {
    if ((cVar1 == '\x03') &&
       (((*(char *)(DAT_0e0734e4 + 0x5a) != '\0' || (*(char *)(DAT_0e0734e4 + 0xb6) != '\0')) ||
        (*(char *)(DAT_0e0734e4 + 0x112) != '\0')))) {
      FUN_0e06d758();
    }
    else {
      switch(cVar6) {
      case '\0':
        FUN_0e070104(0);
        break;
      case '\x01':
        FUN_0e070040(1);
        break;
      case '\x02':
        FUN_0e0700ac(1);
        *DAT_0e0734f4 = 0;
        uVar5 = *DAT_0e0734f8;
        *DAT_0e0734f8 = 0;
        FUN_0e06df6c(0,uVar5);
        break;
      case '\x03':
        if (((*(char *)(DAT_0e0734e4 + 0x5a) != '\0') || (*(char *)(DAT_0e0734e4 + 0xb6) != '\0'))
           || (*(char *)(DAT_0e0734e4 + 0x112) != '\0')) {
          FUN_0e06d71c();
        }
      }
    }
    *pcVar2 = cVar6;
  }
  return;
}

