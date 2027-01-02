
void FUN_0e08b8a6(undefined4 param_1,uint param_2,undefined4 param_3,char *param_4)

{
  byte bVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  byte *pbVar4;
  byte *pbVar5;
  undefined4 uVar6;
  int iVar7;
  byte *pbVar8;
  byte *pbVar9;
  byte bVar10;
  undefined4 extraout_r1;
  uint extraout_r1_00;
  uint extraout_r1_01;
  uint extraout_r1_02;
  uint extraout_r1_03;
  uint extraout_r1_04;
  uint extraout_r1_05;
  uint extraout_r1_06;
  byte bVar11;
  byte bVar12;
  bool bVar13;
  char *local_74;
  char local_70;
  byte local_6f;
  undefined1 auStack_6e [74];
  
  uVar3 = DAT_0e08ba3c;
  uVar2 = DAT_0e08ba38;
  local_74 = param_4;
  do {
    while( true ) {
      do {
        thunk_FUN_0e07d7f0(uVar2,param_2,0xffffffff,0xffffffff);
        local_74 = &local_70;
        thunk_FUN_0e07d594(uVar3,extraout_r1,0xffffffff,0xffffffff);
        iVar7 = FUN_0e08c4a4(&local_74);
        thunk_FUN_0e07d684(uVar3);
        pbVar8 = DAT_0e08ba58;
        pbVar5 = DAT_0e08ba54;
        pbVar9 = DAT_0e08ba44;
        pbVar4 = DAT_0e08ba40;
        param_2 = extraout_r1_00;
      } while (iVar7 != 1);
      param_2 = local_6f & 7;
      bVar12 = local_70 - 1;
      iVar7 = (uint)local_6f << 0x1c;
      bVar11 = local_6f >> 4;
      if (param_2 == 4) break;
      if (param_2 == 5) {
        bVar13 = bVar11 == 1;
        if (bVar13) {
          bVar11 = 0;
          *DAT_0e08ba40 = 0;
        }
        pbVar5 = DAT_0e08ba48;
        bVar1 = *pbVar4;
        if (bVar13) {
          *pbVar9 = bVar11;
        }
        bVar10 = *pbVar9;
        if (bVar13) {
          *pbVar5 = bVar11;
        }
        pbVar8 = pbVar5 + bVar1 + 1;
        if (iVar7 < 0) {
          bVar10 = *(char *)(DAT_0e08ba4c + 0xd) - bVar10;
          if ((bVar10 == 0) || (bVar12 <= bVar10)) {
            thunk_FUN_0e088668(pbVar8,auStack_6e,bVar12);
            bVar10 = *pbVar5 + bVar12;
          }
          else {
            thunk_FUN_0e088668(pbVar8,auStack_6e);
            bVar10 = bVar10 + *pbVar5;
          }
          uVar6 = DAT_0e08ba50;
          *pbVar5 = bVar10;
          *pbVar4 = 0;
          *pbVar9 = 0;
          FUN_0e08b864(uVar6);
          param_2 = extraout_r1_01;
        }
        else {
          thunk_FUN_0e088668(pbVar8,auStack_6e,bVar12);
          *pbVar5 = *pbVar5 + bVar12;
          *pbVar4 = bVar1 + bVar12;
          *pbVar9 = bVar10 + bVar12;
          param_2 = extraout_r1_02;
        }
      }
    }
    bVar13 = bVar11 == 1;
    if (bVar13) {
      bVar11 = 0;
      *DAT_0e08ba54 = 0;
    }
    pbVar4 = DAT_0e08ba5c;
    bVar1 = *pbVar5;
    if (bVar13) {
      *pbVar8 = bVar11;
    }
    bVar10 = *pbVar8;
    if (bVar13) {
      *pbVar4 = bVar11;
    }
    pbVar9 = pbVar4 + bVar1 + 1;
    if (iVar7 < 0) {
      bVar10 = *(char *)(DAT_0e08ba4c + 0xd) - bVar10;
      if ((bVar10 == 0) || (bVar12 <= bVar10)) {
        thunk_FUN_0e088668(pbVar9,auStack_6e,bVar12);
        bVar10 = *pbVar4 + bVar12;
        param_2 = extraout_r1_05;
      }
      else {
        thunk_FUN_0e088668(pbVar9,auStack_6e);
        bVar10 = bVar10 + *pbVar4;
        param_2 = extraout_r1_03;
      }
      *pbVar5 = 0;
      *pbVar8 = 0;
      *pbVar4 = bVar10;
      if (pbVar4[1] == 1) {
        FUN_0e08b77c(DAT_0e08ba60);
        param_2 = extraout_r1_04;
      }
    }
    else {
      thunk_FUN_0e088668(pbVar9,auStack_6e,bVar12);
      *pbVar4 = *pbVar4 + bVar12;
      *pbVar5 = bVar1 + bVar12;
      *pbVar8 = bVar12 + bVar10;
      param_2 = extraout_r1_06;
    }
  } while( true );
}

