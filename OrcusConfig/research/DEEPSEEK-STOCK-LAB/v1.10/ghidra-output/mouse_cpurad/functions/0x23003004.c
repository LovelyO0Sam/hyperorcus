
void FUN_23003004(byte *param_1,int param_2,uint param_3,undefined4 param_4,undefined4 param_5,
                 undefined4 *param_6,undefined4 param_7)

{
  byte bVar1;
  byte bVar2;
  byte *pbVar3;
  byte *pbVar4;
  byte *pbVar5;
  undefined4 uVar6;
  byte *pbVar7;
  byte bVar8;
  uint uVar9;
  byte bVar10;
  uint unaff_r4;
  uint uVar11;
  int iVar12;
  byte *unaff_r6;
  byte *unaff_r9;
  byte *unaff_r10;
  bool bVar13;
  
  do {
    thunk_FUN_0e088668(param_1,param_2,param_3);
    iVar12 = *unaff_r10 + unaff_r4;
    while( true ) {
      *unaff_r9 = 0;
      *unaff_r6 = 0;
      *unaff_r10 = (byte)iVar12;
      if (unaff_r10[1] == 1) {
        FUN_23002d74(DAT_23003058);
      }
      while( true ) {
        while( true ) {
          do {
            thunk_FUN_0e07d7f0();
            param_6 = &param_7;
            thunk_FUN_0e07d594();
            iVar12 = FUN_23003a9c(&param_6);
            thunk_FUN_0e07d684();
            unaff_r6 = DAT_23003050;
            unaff_r9 = DAT_2300304c;
            pbVar4 = DAT_2300303c;
            pbVar3 = DAT_23003038;
          } while (iVar12 != 1);
          uVar9 = param_7._1_1_ & 7;
          bVar8 = (char)param_7 - 1;
          iVar12 = (uint)param_7._1_1_ << 0x1c;
          param_3 = (uint)bVar8;
          bVar10 = param_7._1_1_ >> 4;
          if (uVar9 == 4) break;
          if (uVar9 == 5) {
            bVar13 = bVar10 == 1;
            if (bVar13) {
              bVar10 = 0;
              *DAT_23003038 = 0;
            }
            pbVar5 = DAT_23003040;
            bVar2 = *pbVar3;
            if (bVar13) {
              *pbVar4 = bVar10;
            }
            bVar1 = *pbVar4;
            if (bVar13) {
              *pbVar5 = bVar10;
            }
            pbVar7 = pbVar5 + bVar2 + 1;
            if (iVar12 < 0) {
              uVar9 = (uint)*(byte *)(DAT_23003044 + 0xd) - (uint)bVar1;
              uVar11 = uVar9 & 0xff;
              if ((uVar11 == 0) || (param_3 <= uVar11)) {
                thunk_FUN_0e088668(pbVar7,(int)&param_7 + 2,param_3);
                bVar8 = *pbVar5 + bVar8;
              }
              else {
                thunk_FUN_0e088668(pbVar7,(int)&param_7 + 2);
                bVar8 = (char)uVar9 + *pbVar5;
              }
              uVar6 = DAT_23003048;
              *pbVar5 = bVar8;
              *pbVar3 = 0;
              *pbVar4 = 0;
              FUN_23002e5c(uVar6);
            }
            else {
              thunk_FUN_0e088668(pbVar7,(int)&param_7 + 2,param_3);
              *pbVar5 = *pbVar5 + bVar8;
              *pbVar3 = bVar2 + bVar8;
              *pbVar4 = bVar1 + bVar8;
            }
          }
        }
        bVar13 = bVar10 == 1;
        if (bVar13) {
          bVar10 = 0;
          *DAT_2300304c = 0;
        }
        unaff_r10 = DAT_23003054;
        bVar2 = *unaff_r9;
        if (bVar13) {
          *unaff_r6 = bVar10;
        }
        bVar1 = *unaff_r6;
        if (bVar13) {
          *unaff_r10 = bVar10;
        }
        param_1 = unaff_r10 + bVar2 + 1;
        if (iVar12 < 0) break;
        thunk_FUN_0e088668(param_1,(int)&param_7 + 2,param_3);
        *unaff_r10 = *unaff_r10 + bVar8;
        *unaff_r9 = bVar2 + bVar8;
        *unaff_r6 = bVar8 + bVar1;
      }
      uVar9 = (uint)*(byte *)(DAT_23003044 + 0xd) - (uint)bVar1 & 0xff;
      if ((uVar9 == 0) || (param_3 <= uVar9)) break;
      thunk_FUN_0e088668(param_1,(int)&param_7 + 2);
      iVar12 = uVar9 + *unaff_r10;
    }
    param_2 = (int)&param_7 + 2;
    unaff_r4 = param_3;
  } while( true );
}

