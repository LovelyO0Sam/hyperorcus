
void FUN_0e0704d8(void)

{
  byte *pbVar1;
  char *pcVar2;
  undefined1 uVar3;
  byte bVar4;
  char cVar5;
  code *UNRECOVERED_JUMPTABLE;
  int iVar6;
  int iVar7;
  
  pbVar1 = DAT_0e0706e4;
  if (*DAT_0e0706e0 == '\0') {
    if (*DAT_0e0706f4 == '\x01') {
      *DAT_0e0706e4 = *(byte *)((uint)*(byte *)(DAT_0e0706e8 + 4) * 0xe9 + DAT_0e0706e8 + 0x55);
      thunk_EXT_FUN_23000960();
      goto LAB_0e0704fa;
    }
  }
  else {
    FUN_0e080314(4);
    *pbVar1 = *(byte *)((uint)*(byte *)(DAT_0e0706e8 + 4) * 0xe9 + DAT_0e0706e8 + 0x55);
LAB_0e0704fa:
    FUN_0e07022c(8);
  }
  pcVar2 = DAT_0e0706ec;
  if ((*(int *)(DAT_0e0706ec + 4) != 0) &&
     (UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(DAT_0e0706ec + 4) + 0x3b),
     UNRECOVERED_JUMPTABLE != (code *)0x0)) {
    (*UNRECOVERED_JUMPTABLE)(*pbVar1);
  }
  bVar4 = *pbVar1;
  if (bVar4 < 0x11) {
    if (bVar4 == 0x10) {
      bVar4 = 1;
    }
    *DAT_0e0706f0 = bVar4;
    FUN_0e06de64(1000);
    FUN_0e080314(1);
    iVar6 = (uint)*(byte *)(DAT_0e0706e8 + 4) * 0xe9 + DAT_0e0706e8;
    if (*(char *)(iVar6 + 0x59) == '\0') {
      if (*(int *)(pcVar2 + 4) == 0) {
        return;
      }
      UNRECOVERED_JUMPTABLE = *(code **)(*(int *)(pcVar2 + 4) + 0xf);
      if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
        return;
      }
      uVar3 = 2;
      goto LAB_0e0705a4;
    }
LAB_0e07053c:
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
        goto LAB_0e0705a4;
      }
      if (iVar7 == 0) {
        return;
      }
      goto LAB_0e0706d2;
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
      goto LAB_0e0705a4;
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
        *DAT_0e0706f0 = 1;
        FUN_0e06de64(0xfa);
        FUN_0e080314(3);
        iVar6 = (uint)*(byte *)(DAT_0e0706e8 + 4) * 0xe9 + DAT_0e0706e8;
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
            goto LAB_0e0705a4;
          }
          goto LAB_0e070648;
        }
      }
      else {
        if (bVar4 != 0x80) {
          return;
        }
        *DAT_0e0706f0 = 1;
        FUN_0e06de64(0x7d);
        FUN_0e080314(3);
        iVar6 = (uint)*(byte *)(DAT_0e0706e8 + 4) * 0xe9 + DAT_0e0706e8;
        if (*(char *)(iVar6 + 0x59) == '\0') goto LAB_0e07064c;
      }
      goto LAB_0e07053c;
    }
    *DAT_0e0706f0 = 1;
    FUN_0e06de64(500);
    FUN_0e080314(2);
    iVar6 = (uint)*(byte *)(DAT_0e0706e8 + 4) * 0xe9 + DAT_0e0706e8;
    if (*(char *)(iVar6 + 0x59) != '\0') goto LAB_0e07053c;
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
      goto LAB_0e0705a4;
    }
LAB_0e070648:
    if (cVar5 != '\x02') {
      return;
    }
LAB_0e07064c:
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
LAB_0e0706d2:
    UNRECOVERED_JUMPTABLE = *(code **)(iVar7 + 0xf);
    if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
      return;
    }
  }
  uVar3 = 4;
LAB_0e0705a4:
                    /* WARNING: Could not recover jumptable at 0x0e0705a8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)(uVar3);
  return;
}

