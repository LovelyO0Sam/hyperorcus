
void FUN_23004a3c(void)

{
  char cVar1;
  int iVar2;
  
  iVar2 = DAT_23004b20;
  if (*(int *)(DAT_23004b20 + 0x158) != 0) {
    *(undefined4 *)(DAT_23004b20 + 0x158) = 0;
    FUN_2300444c();
  }
  if (*(int *)(iVar2 + 0x14c) != 0) {
    *(undefined4 *)(iVar2 + 0x14c) = 0;
    FUN_23004068();
    if ((*(char *)(DAT_23004b24 + 2) != '\0') && (*(code **)(DAT_23004b28 + 0x58) != (code *)0x0)) {
      (**(code **)(DAT_23004b28 + 0x58))();
    }
    iVar2 = DAT_23004b20;
    *(undefined4 *)(DAT_23004b20 + 0x144) = 0;
    *(undefined4 *)(iVar2 + 0x148) = 0;
  }
  if (((*(int *)(DAT_23004b20 + 0x150) != 0) &&
      (*(undefined4 *)(DAT_23004b20 + 0x150) = 0, iVar2 = DAT_23004b34,
      *(char *)(DAT_23004b24 + 2) != '\0')) && (*DAT_23004b2c != '\0')) {
    if (*DAT_23004b30 == '\x02') {
      *(uint *)(DAT_23004b34 + 0x400) = *(uint *)(DAT_23004b34 + 0x400) | 4;
      *(undefined4 *)(DAT_23004b38 + 0x504) = 8;
      if (*DAT_23004b3c == '\0') {
        cVar1 = *DAT_23004b40;
        *DAT_23004b40 = '\0';
        if (cVar1 != -1) {
          *DAT_23004b44 = *DAT_23004b44 + '\x01';
          *DAT_23004b48 = 1;
          *DAT_23004b4c = 0;
        }
      }
    }
    else if ((*DAT_23004b30 == '\x01') && (*(int *)(DAT_23004b34 + 0x520) == 0)) {
      *(uint *)(DAT_23004b34 + 0x400) = *(uint *)(DAT_23004b34 + 0x400) | 4;
      *(undefined4 *)(iVar2 + -0x9afc) = 8;
    }
  }
  if (((*(int *)(DAT_23004b20 + 0x154) == 0) ||
      (*(undefined4 *)(DAT_23004b20 + 0x154) = 0, *(char *)(DAT_23004b24 + 2) == '\0')) ||
     (*(code **)(DAT_23004b28 + 0x54) == (code *)0x0)) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x23004ae0. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (**(code **)(DAT_23004b28 + 0x54))();
  return;
}

