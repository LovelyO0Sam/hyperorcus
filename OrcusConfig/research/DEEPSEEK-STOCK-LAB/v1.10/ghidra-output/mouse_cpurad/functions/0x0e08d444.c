
void FUN_0e08d444(void)

{
  char cVar1;
  int iVar2;
  
  iVar2 = DAT_0e08d528;
  if (*(int *)(DAT_0e08d528 + 0x158) != 0) {
    *(undefined4 *)(DAT_0e08d528 + 0x158) = 0;
    FUN_0e08ce54();
  }
  if (*(int *)(iVar2 + 0x14c) != 0) {
    *(undefined4 *)(iVar2 + 0x14c) = 0;
    FUN_0e08ca70();
    if ((*(char *)(DAT_0e08d52c + 2) != '\0') && (*(code **)(DAT_0e08d530 + 0x58) != (code *)0x0)) {
      (**(code **)(DAT_0e08d530 + 0x58))();
    }
    iVar2 = DAT_0e08d528;
    *(undefined4 *)(DAT_0e08d528 + 0x144) = 0;
    *(undefined4 *)(iVar2 + 0x148) = 0;
  }
  if (((*(int *)(DAT_0e08d528 + 0x150) != 0) &&
      (*(undefined4 *)(DAT_0e08d528 + 0x150) = 0, iVar2 = DAT_0e08d53c,
      *(char *)(DAT_0e08d52c + 2) != '\0')) && (*DAT_0e08d534 != '\0')) {
    if (*DAT_0e08d538 == '\x02') {
      *(uint *)(DAT_0e08d53c + 0x400) = *(uint *)(DAT_0e08d53c + 0x400) | 4;
      *(undefined4 *)(DAT_0e08d540 + 0x504) = 8;
      if (*DAT_0e08d544 == '\0') {
        cVar1 = *DAT_0e08d548;
        *DAT_0e08d548 = '\0';
        if (cVar1 != -1) {
          *DAT_0e08d54c = *DAT_0e08d54c + '\x01';
          *DAT_0e08d550 = 1;
          *DAT_0e08d554 = 0;
        }
      }
    }
    else if ((*DAT_0e08d538 == '\x01') && (*(int *)(DAT_0e08d53c + 0x520) == 0)) {
      *(uint *)(DAT_0e08d53c + 0x400) = *(uint *)(DAT_0e08d53c + 0x400) | 4;
      *(undefined4 *)(iVar2 + -0x9afc) = 8;
    }
  }
  if (((*(int *)(DAT_0e08d528 + 0x154) == 0) ||
      (*(undefined4 *)(DAT_0e08d528 + 0x154) = 0, *(char *)(DAT_0e08d52c + 2) == '\0')) ||
     (*(code **)(DAT_0e08d530 + 0x54) == (code *)0x0)) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e08d4e8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (**(code **)(DAT_0e08d530 + 0x54))();
  return;
}

