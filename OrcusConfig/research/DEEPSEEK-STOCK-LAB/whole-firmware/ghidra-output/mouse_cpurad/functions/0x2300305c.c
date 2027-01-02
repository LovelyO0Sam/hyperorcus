
undefined4 FUN_2300305c(void)

{
  byte bVar1;
  byte *pbVar2;
  byte *pbVar3;
  undefined4 uVar4;
  int iVar5;
  byte *pbVar6;
  byte *pbVar7;
  byte bVar8;
  uint uVar9;
  byte bVar10;
  bool bVar11;
  char *local_6c;
  char local_68;
  byte local_67;
  undefined1 auStack_66 [74];
  
  local_6c = &local_68;
  iVar5 = FUN_23003a9c(&local_6c);
  pbVar6 = DAT_230031d4;
  pbVar3 = DAT_230031d0;
  pbVar7 = DAT_230031c0;
  pbVar2 = DAT_230031bc;
  if (iVar5 == 1) {
    uVar9 = local_67 & 7;
    bVar10 = local_68 - 1;
    iVar5 = (uint)local_67 << 0x1c;
    local_67 = local_67 >> 4;
    if (uVar9 == 4) {
      bVar11 = local_67 == 1;
      if (bVar11) {
        local_67 = 0;
        *DAT_230031d0 = 0;
      }
      pbVar2 = DAT_230031d8;
      bVar1 = *pbVar3;
      if (bVar11) {
        *pbVar6 = local_67;
      }
      bVar8 = *pbVar6;
      if (bVar11) {
        *pbVar2 = local_67;
      }
      pbVar7 = pbVar2 + bVar1 + 1;
      if (iVar5 < 0) {
        bVar8 = *(char *)(DAT_230031c8 + 0xd) - bVar8;
        if ((bVar8 == 0) || (bVar10 <= bVar8)) {
          thunk_FUN_0e0885fc(pbVar7,auStack_66,bVar10);
          bVar8 = *pbVar2 + bVar10;
        }
        else {
          thunk_FUN_0e0885fc(pbVar7,auStack_66);
          bVar8 = bVar8 + *pbVar2;
        }
        *pbVar3 = 0;
        *pbVar6 = 0;
        *pbVar2 = bVar8;
        if (pbVar2[1] == 1) {
          FUN_23002d74(DAT_230031dc);
        }
      }
      else {
        thunk_FUN_0e0885fc(pbVar7,auStack_66,bVar10);
        *pbVar2 = *pbVar2 + bVar10;
        *pbVar3 = bVar1 + bVar10;
        *pbVar6 = bVar10 + bVar8;
      }
    }
    else if (uVar9 == 5) {
      bVar11 = local_67 == 1;
      if (bVar11) {
        local_67 = 0;
        *DAT_230031bc = 0;
      }
      pbVar3 = DAT_230031c4;
      bVar1 = *pbVar2;
      if (bVar11) {
        *pbVar7 = local_67;
      }
      bVar8 = *pbVar7;
      if (bVar11) {
        *pbVar3 = local_67;
      }
      pbVar6 = pbVar3 + bVar1 + 1;
      if (iVar5 < 0) {
        bVar8 = *(char *)(DAT_230031c8 + 0xd) - bVar8;
        if ((bVar8 == 0) || (bVar10 <= bVar8)) {
          thunk_FUN_0e0885fc(pbVar6,auStack_66,bVar10);
          bVar8 = *pbVar3 + bVar10;
        }
        else {
          thunk_FUN_0e0885fc(pbVar6,auStack_66);
          bVar8 = bVar8 + *pbVar3;
        }
        uVar4 = DAT_230031cc;
        *pbVar3 = bVar8;
        *pbVar2 = 0;
        *pbVar7 = 0;
        FUN_23002e5c(uVar4);
      }
      else {
        thunk_FUN_0e0885fc(pbVar6,auStack_66,bVar10);
        *pbVar3 = *pbVar3 + bVar10;
        *pbVar2 = bVar1 + bVar10;
        *pbVar7 = bVar8 + bVar10;
      }
    }
  }
  return 1;
}

