
void FUN_0e0b3604(undefined4 param_1,char *param_2)

{
  char *pcVar1;
  char *pcVar2;
  undefined4 uVar3;
  int iVar4;
  char cVar5;
  char cVar6;
  char *local_14;
  
  pcVar2 = DAT_0e0b375c;
  pcVar1 = DAT_0e0b3758;
  cVar6 = *param_2;
  cVar5 = *DAT_0e0b3758;
  local_14 = param_2;
  switch(cVar6) {
  case '\0':
    if (*DAT_0e0b375c == '\0') {
      iVar4 = FUN_0e0be918(*DAT_0e0b3768);
      if (iVar4 != -0x74) {
        if (iVar4 != 0) {
          return;
        }
        *pcVar2 = '\x01';
      }
      cVar5 = *pcVar1;
    }
    if (cVar5 == '\x01') {
      return;
    }
    if (cVar5 == '\x03') {
      cVar6 = '\x01';
      goto LAB_0e0b3640;
    }
LAB_0e0b3638:
    cVar6 = '\x01';
    break;
  case '\x01':
    if (*DAT_0e0b375c != '\0') {
      iVar4 = FUN_0e0be974(*DAT_0e0b3768);
      if (iVar4 != 0) {
        return;
      }
      cVar5 = *pcVar1;
      *pcVar2 = '\0';
    }
    if (cVar5 == '\0') {
      return;
    }
    if (cVar5 == '\x03') {
      cVar6 = '\0';
      goto LAB_0e0b3640;
    }
    goto LAB_0e0b3704;
  case '\x02':
    if (cVar5 != '\x03') {
      return;
    }
    cVar6 = *DAT_0e0b376c;
    if (cVar6 == '\x03') {
      return;
    }
    goto LAB_0e0b3640;
  case '\x03':
    *DAT_0e0b376c = cVar5;
    if (cVar5 == '\x03') {
      return;
    }
    if (((*(char *)(DAT_0e0b3760 + 0x5a) != '\0') || (*(char *)(DAT_0e0b3760 + 0xb6) != '\0')) ||
       (*(char *)(DAT_0e0b3760 + 0x112) != '\0')) {
      FUN_0e0b267c();
      uVar3 = DAT_0e0b3764;
      local_14 = (char *)CONCAT22(local_14._2_2_,0x800);
      while (iVar4 = FUN_0e0bb370(uVar3,&local_14,0,0), iVar4 != 0) {
        FUN_0e0bc250(0x3f,0);
      }
    }
    break;
  case '\x04':
    cVar6 = cVar5 != '\0';
    if (cVar5 == cVar6) {
      return;
    }
    if (cVar5 != '\x03') {
      if (cVar5 == '\0') goto LAB_0e0b3704;
      goto LAB_0e0b3638;
    }
LAB_0e0b3640:
    if (((*(char *)(DAT_0e0b3760 + 0x5a) == '\0') && (*(char *)(DAT_0e0b3760 + 0xb6) == '\0')) &&
       (*(char *)(DAT_0e0b3760 + 0x112) == '\0')) {
      if (cVar6 == '\0') {
LAB_0e0b3704:
        cVar6 = '\0';
        *DAT_0e0b3770 = 0;
      }
      else if (cVar6 == '\x02') {
LAB_0e0b372e:
        *DAT_0e0b3770 = 1;
        *DAT_0e0b3774 = 0;
        *DAT_0e0b3778 = 0;
        cVar6 = '\x02';
      }
    }
    else {
      FUN_0e0b26bc();
      uVar3 = DAT_0e0b3764;
      local_14 = (char *)CONCAT22(local_14._2_2_,0x900);
      while (iVar4 = FUN_0e0bb370(uVar3,&local_14,0,0,param_1), iVar4 != 0) {
        FUN_0e0bc250(0x3f,0);
      }
    }
    break;
  case '\x05':
    if (cVar5 == '\x02') {
      return;
    }
    if (cVar5 == '\x03') {
      cVar6 = '\x02';
      goto LAB_0e0b3640;
    }
    goto LAB_0e0b372e;
  default:
    goto switchD_0e0b3610_default;
  }
  *pcVar1 = cVar6;
switchD_0e0b3610_default:
  return;
}

