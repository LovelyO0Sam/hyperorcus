
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Possible PIC construction at 0x2300360c: Changing call to branch */
/* WARNING: Removing unreachable block (ram,0x23003610) */

void FUN_230034cc(void)

{
  char cVar1;
  ushort uVar2;
  ushort uVar3;
  char cVar4;
  int iVar5;
  int *piVar6;
  int iVar7;
  ushort *puVar8;
  char *pcVar9;
  undefined1 *puVar10;
  undefined4 uVar11;
  
  iVar7 = DAT_23003680;
  piVar6 = DAT_2300367c;
  if (*DAT_2300367c == 0) {
    return;
  }
  *(undefined4 *)(DAT_23003680 + 0x218) = 0;
  *(undefined4 *)(iVar7 + 0x20c) = 0;
  puVar8 = DAT_2300368c;
  iVar5 = DAT_23003688;
  iVar7 = DAT_23003684;
  cVar4 = *(char *)((int)piVar6 + 0x189);
  cVar1 = *(char *)((int)piVar6 + 5);
  if (cVar4 == '\x06') {
    *(undefined4 *)(DAT_23003688 + 0x504) = 4;
    if ((*(uint *)(iVar5 + 0x654c) != (uint)*puVar8) &&
       (*(undefined4 *)(iVar5 + 0x6054) = 1, pcVar9 = DAT_23003690,
       *(uint *)(iVar5 + 0x6554) < *puVar8 - 10)) {
      if (*DAT_23003690 == '\0') {
        *(uint *)(iVar5 + 0x654c) = (uint)*puVar8;
        *(int *)(iVar5 + 0x6548) = *(int *)(iVar5 + 0x654c) + -0x14;
      }
      else {
        *(uint *)(iVar5 + 0x654c) = (uint)*DAT_23003694;
        *(int *)(iVar5 + 0x6548) = *(int *)(iVar5 + 0x654c) + -0x14;
        *pcVar9 = '\0';
      }
    }
    *DAT_23003698 = 0;
  }
  else {
    if (cVar4 == '\b') {
      if (cVar1 == '\0') goto LAB_2300281c;
      *(undefined4 *)(DAT_23003688 + 0x504) = 4;
      *(undefined4 *)(iVar5 + 0x504) = 1;
      *(undefined1 *)((int)piVar6 + 0x189) = 6;
      puVar10 = DAT_23003698;
      iVar7 = DAT_23003684;
      if ((*(uint *)(DAT_23003684 + 0x54c) != (uint)*puVar8) &&
         (*(undefined4 *)(DAT_23003684 + 0x54) = 1, pcVar9 = DAT_23003690,
         *(uint *)(iVar7 + 0x554) < *puVar8 - 10)) {
        if (*DAT_23003690 == '\0') {
          *(uint *)(iVar7 + 0x54c) = (uint)*puVar8;
          *(int *)(iVar7 + 0x548) = *(int *)(iVar7 + 0x54c) + -0x14;
          *puVar10 = 0;
          goto LAB_230035c2;
        }
        *(uint *)(iVar7 + 0x54c) = (uint)*DAT_23003694;
        *(int *)(iVar7 + 0x548) = *(int *)(iVar7 + 0x54c) + -0x14;
        *pcVar9 = '\0';
      }
      *puVar10 = 0;
      goto LAB_230035c2;
    }
    if (cVar4 == '\x01') {
      iVar5 = piVar6[2];
      *(undefined4 *)(DAT_23003684 + 0x54) = 1;
      if ((char)iVar5 == '\0') {
        if (*(uint *)(iVar7 + 0x554) < 0x3d4) {
          uVar11 = 1000;
          goto LAB_23003512;
        }
      }
      else if (*(uint *)(iVar7 + 0x554) < 0x7bc) {
        uVar11 = 2000;
LAB_23003512:
        *(undefined4 *)(iVar7 + 0x54c) = uVar11;
        *(int *)(iVar7 + 0x548) = *(int *)(iVar7 + 0x54c) + -0x14;
        *(undefined4 *)(DAT_23003688 + 0x504) = 4;
      }
    }
  }
  if (cVar1 == '\0') {
LAB_2300281c:
    if ((*(char *)(DAT_23002844 + 8) == '\0') || (*(ushort *)(DAT_23002848 + 6) == 0)) {
      return;
    }
    if (*DAT_2300284c + 1 < (uint)(*(ushort *)(DAT_23002848 + 6) >> 1)) {
      *DAT_2300284c = *DAT_2300284c + 1;
      return;
    }
    *DAT_2300284c = 0;
    if (*(code **)(DAT_2300280c + 0x30) != (code *)0x0) {
      (**(code **)(DAT_2300280c + 0x30))();
    }
    FUN_23002320();
    *(undefined1 *)(DAT_23002810 + 8) = 0;
    *DAT_23002814 = 0;
    *DAT_23002818 = 0xc;
    return;
  }
LAB_230035c2:
  if ((*DAT_2300369c != '\0') && (*DAT_230036a0 == '\0')) {
    *DAT_230036a0 = '\x01';
    *DAT_230036a8 = *DAT_230036a4;
  }
  puVar8 = DAT_230036a8;
  if (((char)piVar6[1] != '\0') &&
     (uVar2 = *DAT_230036a8, uVar3 = *DAT_230036ac, *DAT_230036a8 = uVar2 + 2,
     uVar3 <= (ushort)(uVar2 + 2))) {
    *puVar8 = 0;
    *(short *)(DAT_230036b0 + 0x12) = *(short *)(DAT_230036b0 + 0x12) + 1;
    FUN_23002320();
    func_0x23000430(DAT_230036b4,1);
                    /* WARNING: Bad instruction - Truncating control flow here */
    halt_baddata();
  }
  return;
}

