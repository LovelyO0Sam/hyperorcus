
void FUN_0e08d354(void)

{
  char cVar1;
  int iVar2;
  
  iVar2 = DAT_0e08d438;
  if (*(int *)(DAT_0e08d438 + 0x158) != 0) {
    *(undefined4 *)(DAT_0e08d438 + 0x158) = 0;
    FUN_0e08cd64();
  }
  if (*(int *)(iVar2 + 0x14c) != 0) {
    *(undefined4 *)(iVar2 + 0x14c) = 0;
    FUN_0e08c980();
    if ((*(char *)(DAT_0e08d43c + 2) != '\0') && (*(code **)(DAT_0e08d440 + 0x58) != (code *)0x0)) {
      (**(code **)(DAT_0e08d440 + 0x58))();
    }
    iVar2 = DAT_0e08d438;
    *(undefined4 *)(DAT_0e08d438 + 0x144) = 0;
    *(undefined4 *)(iVar2 + 0x148) = 0;
  }
  if (((*(int *)(DAT_0e08d438 + 0x150) != 0) &&
      (*(undefined4 *)(DAT_0e08d438 + 0x150) = 0, iVar2 = DAT_0e08d44c,
      *(char *)(DAT_0e08d43c + 2) != '\0')) && (*DAT_0e08d444 != '\0')) {
    if (*DAT_0e08d448 == '\x02') {
      *(uint *)(DAT_0e08d44c + 0x400) = *(uint *)(DAT_0e08d44c + 0x400) | 4;
      *(undefined4 *)(DAT_0e08d450 + 0x504) = 8;
      if (*DAT_0e08d454 == '\0') {
        cVar1 = *DAT_0e08d458;
        *DAT_0e08d458 = '\0';
        if (cVar1 != -1) {
          *DAT_0e08d45c = *DAT_0e08d45c + '\x01';
          *DAT_0e08d460 = 1;
          *DAT_0e08d464 = 0;
        }
      }
    }
    else if ((*DAT_0e08d448 == '\x01') && (*(int *)(DAT_0e08d44c + 0x520) == 0)) {
      *(uint *)(DAT_0e08d44c + 0x400) = *(uint *)(DAT_0e08d44c + 0x400) | 4;
      *(undefined4 *)(iVar2 + -0x9afc) = 8;
    }
  }
  if (((*(int *)(DAT_0e08d438 + 0x154) == 0) ||
      (*(undefined4 *)(DAT_0e08d438 + 0x154) = 0, *(char *)(DAT_0e08d43c + 2) == '\0')) ||
     (*(code **)(DAT_0e08d440 + 0x54) == (code *)0x0)) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e08d3f8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (**(code **)(DAT_0e08d440 + 0x54))();
  return;
}

