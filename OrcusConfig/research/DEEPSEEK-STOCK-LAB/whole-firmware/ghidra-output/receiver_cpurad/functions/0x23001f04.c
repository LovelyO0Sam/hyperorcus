
undefined4 FUN_23001f04(void)

{
  int iVar1;
  byte *pbVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  byte *pbVar7;
  undefined1 uVar8;
  byte bVar9;
  uint uVar10;
  byte bVar11;
  byte *pbVar12;
  char *local_3c;
  undefined4 local_38;
  uint local_34;
  char local_30;
  byte local_2f;
  byte local_2e;
  undefined2 local_2d;
  ushort local_2b;
  undefined2 local_29;
  undefined2 local_27;
  
  local_3c = &local_30;
  iVar4 = FUN_23002974(&local_3c);
  iVar5 = DAT_230020c0;
  pbVar12 = DAT_230020bc;
  iVar3 = DAT_230020b8;
  pbVar2 = DAT_230020b4;
  iVar1 = DAT_230020b0;
  pbVar7 = DAT_230020ac;
  if (iVar4 != 1) {
    return 1;
  }
  iVar4 = -((int)((uint)local_2f << 0x1c) >> 0x1f);
  bVar9 = local_30 - 1;
  uVar10 = (uint)bVar9;
  switch(local_2f & 7) {
  case 2:
    local_34 = 0;
    if (uVar10 == 1) {
      local_38 = (uint)(local_2e & 0x1f);
      if (*DAT_230020a8 == '\0') {
        return 2;
      }
      goto LAB_23001fae;
    }
    bVar9 = local_2e >> 6;
    local_38._0_2_ = (ushort)(local_2e & 0x1f);
    if (bVar9 == 1) {
      if ((int)((uint)local_2e << 0x1a) < 0) {
LAB_23001fc8:
        local_38._0_2_ = CONCAT11(bVar9,local_2e) & 0xff1f;
      }
      else {
        uVar8 = 0xff;
LAB_23001f70:
        local_38._0_2_ = CONCAT11(uVar8,local_2e) & 0xff1f;
      }
    }
    else if (bVar9 == 2) {
      if ((int)((uint)local_2e << 0x1a) < 0) goto LAB_23001fc8;
      uVar8 = 0xfe;
      goto LAB_23001f70;
    }
    local_38 = CONCAT22(local_2d,(ushort)local_38);
    local_34 = (uint)local_2b;
    if (*DAT_230020a8 == '\0') {
      return 2;
    }
    FUN_230017a0(2,&local_38);
    if (uVar10 != 9) {
      return 1;
    }
    local_38 = CONCAT22(local_29,(short)local_38) & 0xffff00ff;
    local_34 = CONCAT22(local_34._2_2_,local_27);
LAB_23001fae:
    FUN_230017a0(2,&local_38);
    return 1;
  case 3:
    pbVar12 = DAT_230020ac;
    iVar5 = DAT_230020b0;
    if (iVar4 == 0) {
LAB_23001fd4:
      if (local_2f >> 4 == 1) {
        *pbVar12 = (byte)iVar4;
      }
      bVar11 = *pbVar12;
      iVar5 = bVar11 + 1 + iVar5;
LAB_23001fe6:
      thunk_FUN_0e0c27fa(iVar5,&local_2e,uVar10);
      *pbVar12 = bVar11 + bVar9;
      return 1;
    }
    bVar9 = *DAT_230020ac;
    thunk_FUN_0e0c27fa(bVar9 + 1 + DAT_230020b0,&local_2e,uVar10);
    *pbVar7 = 0;
    uVar10 = bVar9 + uVar10 & 0xff;
    if (*DAT_230020a8 == '\0') {
      return 2;
    }
    if (uVar10 == 0) {
      return 1;
    }
    uVar6 = 3;
    pbVar7 = (byte *)(iVar1 + 1);
    break;
  case 4:
    pbVar12 = DAT_230020b4;
    iVar5 = DAT_230020b8;
    if (iVar4 == 0) goto LAB_23001fd4;
    bVar9 = *DAT_230020b4;
    thunk_FUN_0e0c27fa(bVar9 + 1 + DAT_230020b8,&local_2e,uVar10);
    *pbVar2 = 0;
    uVar10 = bVar9 + uVar10 & 0xff;
    if (*DAT_230020a8 == '\0') {
      return 2;
    }
    if (uVar10 == 0) {
      return 1;
    }
    uVar6 = 4;
    pbVar7 = (byte *)(iVar3 + 1);
    break;
  case 5:
    if (iVar4 != 0) {
      bVar11 = *DAT_230020bc;
      thunk_FUN_0e0c27fa(DAT_230020c0 + (uint)bVar11,&local_2e,uVar10);
      *pbVar12 = bVar11 + bVar9;
      thunk_FUN_0e0b2d3c(iVar5);
      thunk_FUN_0e0c2814(iVar5,0,*pbVar12);
      return 1;
    }
    if (local_2f >> 4 == 1) {
      *DAT_230020bc = 0;
    }
    bVar11 = *pbVar12;
    iVar5 = iVar5 + (uint)bVar11;
    goto LAB_23001fe6;
  case 6:
    if (*DAT_230020a8 == '\0') {
      return 2;
    }
    if (uVar10 == 0) {
      return 1;
    }
    uVar6 = 6;
    pbVar7 = &local_2e;
    break;
  default:
    goto switchD_23001f32_default;
  }
  FUN_230017ec(uVar6,pbVar7,uVar10);
switchD_23001f32_default:
  return 1;
}

