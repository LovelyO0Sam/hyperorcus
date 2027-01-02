
void FUN_0e08ca70(void)

{
  byte bVar1;
  byte bVar2;
  ushort uVar3;
  ushort uVar4;
  char *pcVar5;
  ushort *puVar6;
  int iVar7;
  char *pcVar8;
  char *pcVar9;
  byte *pbVar10;
  int iVar11;
  
  pbVar10 = DAT_0e08cc4c;
  pcVar9 = DAT_0e08cc48;
  pcVar8 = DAT_0e08cc44;
  iVar7 = DAT_0e08cc3c;
  pcVar5 = DAT_0e08cc14;
  if (*DAT_0e08cc14 == '\0') {
    return;
  }
  if (DAT_0e08cc14[0x186] == '\x04') {
    if (*DAT_0e08cc38 == '\x01') {
      if (*(uint *)(DAT_0e08cc3c + 0x54c) == (uint)*DAT_0e08cc40) goto LAB_0e08ca8a;
      *(uint *)(DAT_0e08cc3c + 0x54c) = (uint)*DAT_0e08cc40;
      *(int *)(iVar7 + 0x548) = *(int *)(iVar7 + 0x54c) + -0x11;
      *(int *)(iVar7 + 0x544) = *(int *)(iVar7 + 0x54c) + -0x10;
      iVar11 = 0;
      *(undefined4 *)(iVar7 + 0x540) = 0;
    }
    else {
      if ((*DAT_0e08cc38 != '\x02') || (*(uint *)(DAT_0e08cc3c + 0x54c) == (uint)*DAT_0e08cc40))
      goto LAB_0e08ca8a;
      *(uint *)(DAT_0e08cc3c + 0x54c) = (uint)*DAT_0e08cc40;
      *(int *)(iVar7 + 0x548) = *(int *)(iVar7 + 0x54c) + -0x11;
      *(undefined4 *)(iVar7 + 0x544) = 0;
      *(int *)(iVar7 + 0x540) = *(int *)(iVar7 + 0x54c) + -0x29;
      iVar11 = *(int *)(iVar7 + 0x54c) + -0x3f;
    }
    *(int *)(iVar7 + 0x550) = iVar11;
    *(int *)(iVar7 + 0x554) = *(int *)(iVar7 + 0x54c) + -0x2f;
    *(int *)(iVar7 + 0x558) = *(int *)(iVar7 + 0x54c) + -10;
  }
  else if (((DAT_0e08cc14[0x186] == '\b') && (*DAT_0e08cc44 != '\0')) && (DAT_0e08cc14[1] != '\0'))
  {
    if (*DAT_0e08cc48 == '\0') {
      if (*DAT_0e08cc38 != '\x01') {
        if ((*DAT_0e08cc38 == '\x02') && (*DAT_0e08cc58 <= *DAT_0e08cc54)) {
          *DAT_0e08cc54 = 0;
          *pcVar9 = '\x01';
        }
        goto LAB_0e08ca8a;
      }
      bVar1 = *DAT_0e08cc4c;
      bVar2 = *DAT_0e08cc50;
      *DAT_0e08cc4c = bVar1 + 1;
      if ((int)(uint)(byte)(bVar1 + 1) < (int)(bVar2 - 1)) goto LAB_0e08ca8a;
      *pbVar10 = 0;
      pbVar10 = DAT_0e08cc54;
      bVar1 = *DAT_0e08cc54;
      bVar2 = *DAT_0e08cc58;
      *DAT_0e08cc54 = bVar1 + 1;
      if ((byte)(bVar1 + 1) < bVar2) {
        *DAT_0e08cc5c = 1;
      }
      else {
        *pbVar10 = 0;
        *pcVar9 = '\x01';
      }
    }
    else {
      bVar1 = *DAT_0e08cc4c;
      bVar2 = *DAT_0e08cc60;
      *DAT_0e08cc4c = bVar1 + 1;
      if ((byte)(bVar1 + 1) < bVar2) goto LAB_0e08ca8a;
      *pbVar10 = 0;
      *DAT_0e08cc5c = 1;
      *DAT_0e08cc64 = 1;
    }
    *pcVar8 = '\0';
  }
LAB_0e08ca8a:
  if (pcVar5[2] == '\0') {
    FUN_0e08be8c();
    return;
  }
  if ((*DAT_0e08cc18 != '\0') && (*DAT_0e08cc1c == '\0')) {
    *DAT_0e08cc1c = '\x01';
    *DAT_0e08cc24 = *DAT_0e08cc20;
  }
  puVar6 = DAT_0e08cc24;
  if ((pcVar5[1] != '\0') &&
     (uVar3 = *DAT_0e08cc24, uVar4 = *DAT_0e08cc28, *DAT_0e08cc24 = uVar3 + 1, iVar7 = DAT_0e08cc2c,
     uVar4 <= (ushort)(uVar3 + 1))) {
    *puVar6 = 0;
    *(short *)(iVar7 + 0x10) = *(short *)(iVar7 + 0x10) + 1;
    FUN_0e08bdec();
    FUN_0e088a1e(DAT_0e08cc30,1);
    FUN_0e088a1e(DAT_0e08cc34,0);
  }
  FUN_0e08ca4c();
  return;
}

