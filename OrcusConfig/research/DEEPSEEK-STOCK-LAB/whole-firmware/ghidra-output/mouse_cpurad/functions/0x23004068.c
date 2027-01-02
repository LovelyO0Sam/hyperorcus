
void FUN_23004068(void)

{
  byte bVar1;
  byte bVar2;
  ushort uVar3;
  ushort uVar4;
  char *pcVar5;
  ushort *puVar6;
  char *pcVar7;
  char *pcVar8;
  byte *pbVar9;
  int iVar10;
  int iVar11;
  uint uVar12;
  char cVar13;
  
  pbVar9 = DAT_23004244;
  pcVar8 = DAT_23004240;
  pcVar7 = DAT_2300423c;
  iVar10 = DAT_23004234;
  pcVar5 = DAT_2300420c;
  if (*DAT_2300420c == '\0') {
    return;
  }
  if (DAT_2300420c[0x186] == '\x04') {
    if (*DAT_23004230 == '\x01') {
      if (*(uint *)(DAT_23004234 + 0x54c) == (uint)*DAT_23004238) goto LAB_23004082;
      *(uint *)(DAT_23004234 + 0x54c) = (uint)*DAT_23004238;
      *(int *)(iVar10 + 0x548) = *(int *)(iVar10 + 0x54c) + -0x11;
      *(int *)(iVar10 + 0x544) = *(int *)(iVar10 + 0x54c) + -0x10;
      iVar11 = 0;
      *(undefined4 *)(iVar10 + 0x540) = 0;
    }
    else {
      if ((*DAT_23004230 != '\x02') || (*(uint *)(DAT_23004234 + 0x54c) == (uint)*DAT_23004238))
      goto LAB_23004082;
      *(uint *)(DAT_23004234 + 0x54c) = (uint)*DAT_23004238;
      *(int *)(iVar10 + 0x548) = *(int *)(iVar10 + 0x54c) + -0x11;
      *(undefined4 *)(iVar10 + 0x544) = 0;
      *(int *)(iVar10 + 0x540) = *(int *)(iVar10 + 0x54c) + -0x29;
      iVar11 = *(int *)(iVar10 + 0x54c) + -0x3f;
    }
    *(int *)(iVar10 + 0x550) = iVar11;
    *(int *)(iVar10 + 0x554) = *(int *)(iVar10 + 0x54c) + -0x2f;
    *(int *)(iVar10 + 0x558) = *(int *)(iVar10 + 0x54c) + -10;
  }
  else if (((DAT_2300420c[0x186] == '\b') && (*DAT_2300423c != '\0')) && (DAT_2300420c[1] != '\0'))
  {
    if (*DAT_23004240 == '\0') {
      if (*DAT_23004230 != '\x01') {
        if ((*DAT_23004230 == '\x02') && (*DAT_23004250 <= *DAT_2300424c)) {
          *DAT_2300424c = 0;
          *pcVar8 = '\x01';
        }
        goto LAB_23004082;
      }
      bVar1 = *DAT_23004244;
      bVar2 = *DAT_23004248;
      *DAT_23004244 = bVar1 + 1;
      if ((int)(uint)(byte)(bVar1 + 1) < (int)(bVar2 - 1)) goto LAB_23004082;
      *pbVar9 = 0;
      pbVar9 = DAT_2300424c;
      bVar1 = *DAT_2300424c;
      bVar2 = *DAT_23004250;
      *DAT_2300424c = bVar1 + 1;
      if ((byte)(bVar1 + 1) < bVar2) {
        *DAT_23004254 = 1;
      }
      else {
        *pbVar9 = 0;
        *pcVar8 = '\x01';
      }
    }
    else {
      bVar1 = *DAT_23004244;
      bVar2 = *DAT_23004258;
      *DAT_23004244 = bVar1 + 1;
      if ((byte)(bVar1 + 1) < bVar2) goto LAB_23004082;
      *pbVar9 = 0;
      *DAT_23004254 = 1;
      *DAT_2300425c = 1;
    }
    *pcVar7 = '\0';
  }
LAB_23004082:
  if (pcVar5[2] == '\0') {
    if (((*(char *)(DAT_230034b0 + 5) != '\0') &&
        (uVar3 = *(ushort *)(DAT_230034b4 + 0xe), uVar3 != 0)) &&
       (uVar12 = *DAT_230034b8, *DAT_230034b8 = uVar12 + 1, (uint)uVar3 << 1 <= uVar12 + 1)) {
      func_0x230008a8(0);
      *DAT_230034bc = 0xc;
    }
    return;
  }
  if ((*DAT_23004210 != '\0') && (*DAT_23004214 == '\0')) {
    *DAT_23004214 = '\x01';
    *DAT_2300421c = *DAT_23004218;
  }
  puVar6 = DAT_2300421c;
  if ((pcVar5[1] != '\0') &&
     (uVar3 = *DAT_2300421c, uVar4 = *DAT_23004220, *DAT_2300421c = uVar3 + 1, iVar10 = DAT_23004224
     , uVar4 <= (ushort)(uVar3 + 1))) {
    *puVar6 = 0;
    *(short *)(iVar10 + 0x10) = *(short *)(iVar10 + 0x10) + 1;
    FUN_230033e4();
    func_0x23000016(DAT_23004228,1);
    func_0x23000016(DAT_2300422c,0);
  }
  pcVar5 = DAT_23004064;
  if (*DAT_23004064 == '\0') {
    cVar13 = '\x03';
    do {
      iVar10 = FUN_23004d88(cVar13);
      if (iVar10 != 0) {
        *pcVar5 = cVar13;
        return;
      }
      cVar13 = cVar13 + '\x01';
    } while (cVar13 != '\a');
  }
  return;
}

