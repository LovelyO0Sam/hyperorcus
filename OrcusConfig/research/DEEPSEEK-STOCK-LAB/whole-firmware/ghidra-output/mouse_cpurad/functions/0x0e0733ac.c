
void FUN_0e0733ac(undefined4 param_1,char *param_2)

{
  char cVar1;
  char *pcVar2;
  char *pcVar3;
  int iVar4;
  undefined4 uVar5;
  char cVar6;
  
  pcVar2 = DAT_0e0734b8;
  cVar1 = *param_2;
  cVar6 = *DAT_0e0734b8;
  switch(cVar1) {
  case '\0':
    cVar6 = '\x01';
    break;
  case '\x01':
    cVar6 = '\0';
    break;
  case '\x02':
    if (cVar6 == '\x03') {
      cVar6 = *DAT_0e0734c0;
      FUN_0e06df48();
    }
    break;
  case '\x03':
    *DAT_0e0734c0 = cVar6;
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
  pcVar3 = DAT_0e0734c4;
  if (*param_2 == '\0') {
    if ((*DAT_0e0734c4 == '\0') && (iVar4 = FUN_0e08175a(*DAT_0e0734c8), iVar4 != -0x74)) {
      if (iVar4 != 0) {
        return;
      }
      *pcVar3 = '\x01';
    }
  }
  else if ((*param_2 == '\x01') && (*DAT_0e0734c4 != '\0')) {
    iVar4 = FUN_0e0817b6(*DAT_0e0734c8);
    if (iVar4 != 0) {
      return;
    }
    *pcVar3 = '\0';
  }
  cVar1 = *pcVar2;
  if (cVar6 != cVar1) {
    if ((cVar1 == '\x03') &&
       (((*(char *)(DAT_0e0734bc + 0x5a) != '\0' || (*(char *)(DAT_0e0734bc + 0xb6) != '\0')) ||
        (*(char *)(DAT_0e0734bc + 0x112) != '\0')))) {
      FUN_0e06d734();
    }
    else {
      switch(cVar6) {
      case '\0':
        FUN_0e0700dc(0);
        break;
      case '\x01':
        FUN_0e070018(1);
        break;
      case '\x02':
        FUN_0e070084(1);
        *DAT_0e0734cc = 0;
        uVar5 = *DAT_0e0734d0;
        *DAT_0e0734d0 = 0;
        FUN_0e06df48(0,uVar5);
        break;
      case '\x03':
        if (((*(char *)(DAT_0e0734bc + 0x5a) != '\0') || (*(char *)(DAT_0e0734bc + 0xb6) != '\0'))
           || (*(char *)(DAT_0e0734bc + 0x112) != '\0')) {
          FUN_0e06d6f8();
        }
      }
    }
    *pcVar2 = cVar6;
  }
  return;
}

