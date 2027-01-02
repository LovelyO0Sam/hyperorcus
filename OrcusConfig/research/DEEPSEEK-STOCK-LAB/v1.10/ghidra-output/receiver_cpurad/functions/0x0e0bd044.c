
undefined4 thunk_FUN_0e0b2514(void)

{
  int *piVar1;
  int iVar2;
  char *pcVar3;
  undefined4 *puVar4;
  char *pcVar5;
  int iVar6;
  undefined4 uVar7;
  undefined4 uVar8;
  char cVar9;
  byte bVar10;
  undefined1 uVar11;
  
  iVar2 = DAT_0e0b25d0;
  piVar1 = DAT_0e0b25cc;
  if (*DAT_0e0b25cc != 1) {
    return 0;
  }
  thunk_FUN_23001c98(4);
  iVar6 = thunk_FUN_23001c50(4,iVar2);
  pcVar3 = DAT_0e0b25d4;
  if (iVar6 == 0) {
    FUN_0e0bcf52(piVar1);
    return 0;
  }
  uVar7 = *(undefined4 *)(iVar2 + 4);
  uVar8 = *(undefined4 *)(iVar2 + 8);
  bVar10 = *(byte *)(iVar2 + 2) & 0x3f;
  *(undefined4 *)DAT_0e0b25d4 = uVar7;
  *(undefined4 *)(pcVar3 + 4) = uVar8;
  if (bVar10 == 5) {
    cVar9 = '\x03';
    *(undefined4 *)(pcVar3 + 1) = uVar7;
    *(undefined4 *)(pcVar3 + 5) = uVar8;
  }
  else {
    if (bVar10 == 6) {
      cVar9 = *(char *)(iVar2 + 4);
      if (cVar9 == '\x01') {
        uVar11 = 3;
      }
      else {
        if (cVar9 != '\x02') {
          return 0;
        }
        uVar11 = 2;
      }
      goto LAB_0e0b2568;
    }
    if (bVar10 != 4) {
      return 0;
    }
    *(undefined4 *)(pcVar3 + 1) = uVar7;
    *(undefined4 *)(pcVar3 + 5) = uVar8;
    cVar9 = '\x04';
  }
  uVar11 = 9;
LAB_0e0b2568:
  piVar1 = DAT_0e0b25cc;
  *pcVar3 = cVar9;
  FUN_0e0bcf52(piVar1);
  iVar6 = FUN_0e0b2bd4(DAT_0e0b25d4,uVar11);
  pcVar5 = DAT_0e0b25e0;
  puVar4 = DAT_0e0b25d8;
  if (iVar6 == 0) {
    if (bVar10 == 5) {
      *DAT_0e0b25d8 = *(undefined4 *)(pcVar3 + 1);
      puVar4[1] = *(undefined4 *)(DAT_0e0b25dc + 4);
    }
    else if (bVar10 == 6) {
      if (*(char *)(iVar2 + 4) == '\x01') {
        *DAT_0e0b25e0 = pcVar3[1];
        pcVar5[1] = pcVar3[2];
      }
      else if (*(char *)(iVar2 + 4) == '\x02') {
        *DAT_0e0b25e4 = pcVar3[1];
      }
    }
  }
  return 0;
}

