
void FUN_0e070500(void)

{
  byte *pbVar1;
  char *pcVar2;
  undefined1 uVar3;
  byte bVar4;
  char cVar5;
  code *UNRECOVERED_JUMPTABLE;
  int iVar6;
  int iVar7;
  
  pbVar1 = DAT_0e07070c;
  if (*DAT_0e070708 == '\0') {
    if (*DAT_0e07071c == '\x01') {
      *DAT_0e07070c = *(byte *)((uint)*(byte *)(DAT_0e070710 + 4) * 0xe9 + DAT_0e070710 + 0x55);
      thunk_EXT_FUN_23000960();
      goto LAB_0e070522;
    }
  }
  else {
    FUN_0e08034c(4);
    *pbVar1 = *(byte *)((uint)*(byte *)(DAT_0e070710 + 4) * 0xe9 + DAT_0e070710 + 0x55);
LAB_0e070522:
    FUN_0e070254(8);
  }
  pcVar2 = DAT_0e070714;
  if ((*(int *)(DAT_0e070714 + 4) != 0) &&
     (UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(DAT_0e070714 + 4) + 0x3b),
     UNRECOVERED_JUMPTABLE != (code *)0x0)) {
    (*UNRECOVERED_JUMPTABLE)(*pbVar1);
  }
  bVar4 = *pbVar1;
  if (bVar4 < 0x11) {
    if (bVar4 == 0x10) {
      bVar4 = 1;
    }
    *DAT_0e070718 = bVar4;
    FUN_0e06de88(1000);
    FUN_0e08034c(1);
    iVar6 = (uint)*(byte *)(DAT_0e070710 + 4) * 0xe9 + DAT_0e070710;
    if (*(char *)(iVar6 + 0x59) == '\0') {
      if (*(int *)(pcVar2 + 4) == 0) {
        return;
      }
      UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(pcVar2 + 4) + 0xf);
      if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
        return;
      }
      uVar3 = 2;
      goto LAB_0e0705cc;
    }
LAB_0e070564:
    iVar7 = *(int *)(pcVar2 + 4);
    if (*pcVar2 != '\x04') {
      if (*(char *)(iVar6 + 0x5d) != '\0') {
        if (iVar7 == 0) {
          return;
        }
        if (*(int *)(iVar7 + 0xf) == 0) {
          return;
        }
        iVar6 = (**(code **)(iVar7 + 7))();
        if (iVar6 == 5) {
          return;
        }
        uVar3 = 5;
        UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(pcVar2 + 4) + 0xf);
        goto LAB_0e0705cc;
      }
      if (iVar7 == 0) {
        return;
      }
      goto LAB_0e0706fa;
    }
    if (*(char *)(iVar6 + 0x5d) == '\0') {
      if (iVar7 == 0) {
        return;
      }
      UNRECOVERED_JUMPTABLE = *(code **)(iVar7 + 0xf);
      uVar3 = 4;
      if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
        return;
      }
      goto LAB_0e0705cc;
    }
    if (iVar7 == 0) {
      return;
    }
    if (*(int *)(iVar7 + 0xf) == 0) {
      return;
    }
    iVar6 = (**(code **)(iVar7 + 7))();
    if (iVar6 == 4) {
      if (*(code **)(*(int *)(pcVar2 + 4) + 0xb) == (code *)0x0) {
        return;
      }
      iVar6 = (**(code **)(*(int *)(pcVar2 + 4) + 0xb))();
      if (iVar6 == 3) {
        return;
      }
    }
    UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(pcVar2 + 4) + 0xf);
  }
  else {
    if (bVar4 != 0x20) {
      if (bVar4 == 0x40) {
        *DAT_0e070718 = 1;
        FUN_0e06de88(0xfa);
        FUN_0e08034c(3);
        iVar6 = (uint)*(byte *)(DAT_0e070710 + 4) * 0xe9 + DAT_0e070710;
        if (*(char *)(iVar6 + 0x59) == '\0') {
          cVar5 = *pcVar2;
          if (cVar5 == '\x04') {
            if (*(int *)(pcVar2 + 4) == 0) {
              return;
            }
            UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(pcVar2 + 4) + 7);
            if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
              return;
            }
            iVar6 = (*UNRECOVERED_JUMPTABLE)();
            if (iVar6 == 7) {
              return;
            }
            UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(pcVar2 + 4) + 0xf);
            if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
              return;
            }
            uVar3 = 7;
            goto LAB_0e0705cc;
          }
          goto LAB_0e070670;
        }
      }
      else {
        if (bVar4 != 0x80) {
          return;
        }
        *DAT_0e070718 = 1;
        FUN_0e06de88(0x7d);
        FUN_0e08034c(3);
        iVar6 = (uint)*(byte *)(DAT_0e070710 + 4) * 0xe9 + DAT_0e070710;
        if (*(char *)(iVar6 + 0x59) == '\0') goto LAB_0e070674;
      }
      goto LAB_0e070564;
    }
    *DAT_0e070718 = 1;
    FUN_0e06de88(500);
    FUN_0e08034c(2);
    iVar6 = (uint)*(byte *)(DAT_0e070710 + 4) * 0xe9 + DAT_0e070710;
    if (*(char *)(iVar6 + 0x59) != '\0') goto LAB_0e070564;
    cVar5 = *pcVar2;
    if (cVar5 == '\x04') {
      if (*(int *)(pcVar2 + 4) == 0) {
        return;
      }
      UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(pcVar2 + 4) + 7);
      if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
        return;
      }
      iVar6 = (*UNRECOVERED_JUMPTABLE)();
      if (iVar6 == 6) {
        return;
      }
      UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(pcVar2 + 4) + 0xf);
      if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
        return;
      }
      uVar3 = 6;
      goto LAB_0e0705cc;
    }
LAB_0e070670:
    if (cVar5 != '\x02') {
      return;
    }
LAB_0e070674:
    if (*(int *)(pcVar2 + 4) == 0) {
      return;
    }
    UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(pcVar2 + 4) + 7);
    if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
      return;
    }
    iVar6 = (*UNRECOVERED_JUMPTABLE)();
    if (iVar6 == 4) {
      return;
    }
    iVar7 = *(int *)(pcVar2 + 4);
LAB_0e0706fa:
    UNRECOVERED_JUMPTABLE = *(code **)(iVar7 + 0xf);
    if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
      return;
    }
  }
  uVar3 = 4;
LAB_0e0705cc:
                    /* WARNING: Could not recover jumptable at 0x0e0705d0. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)(uVar3);
  return;
}

