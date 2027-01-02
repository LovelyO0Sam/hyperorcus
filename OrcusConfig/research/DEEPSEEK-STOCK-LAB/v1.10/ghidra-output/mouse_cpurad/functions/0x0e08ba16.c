
void thunk_FUN_0e08b9e6(void)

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
  byte bVar11;
  byte unaff_r5;
  byte *unaff_r6;
  byte *unaff_r9;
  byte *unaff_r10;
  bool bVar12;
  undefined4 uStack00000004;
  undefined4 uStack00000008;
  
  do {
    *unaff_r9 = 0;
    *unaff_r6 = 0;
    *unaff_r10 = unaff_r5;
    if (unaff_r10[1] == 1) {
      FUN_0e08b77c(DAT_0e08ba60);
    }
    while( true ) {
      while( true ) {
        do {
          thunk_FUN_0e07d7f0();
          uStack00000004 = &uStack00000008;
          thunk_FUN_0e07d594();
          iVar5 = FUN_0e08c4a4(&uStack00000004);
          thunk_FUN_0e07d684();
          unaff_r6 = DAT_0e08ba58;
          unaff_r9 = DAT_0e08ba54;
          pbVar2 = DAT_0e08ba44;
          pbVar7 = DAT_0e08ba40;
        } while (iVar5 != 1);
        uVar9 = uStack00000008._1_1_ & 7;
        bVar11 = (char)uStack00000008 - 1;
        iVar5 = (uint)uStack00000008._1_1_ << 0x1c;
        bVar10 = uStack00000008._1_1_ >> 4;
        if (uVar9 == 4) break;
        if (uVar9 == 5) {
          bVar12 = bVar10 == 1;
          if (bVar12) {
            bVar10 = 0;
            *DAT_0e08ba40 = 0;
          }
          pbVar3 = DAT_0e08ba48;
          bVar1 = *pbVar7;
          if (bVar12) {
            *pbVar2 = bVar10;
          }
          bVar8 = *pbVar2;
          if (bVar12) {
            *pbVar3 = bVar10;
          }
          pbVar6 = pbVar3 + bVar1 + 1;
          if (iVar5 < 0) {
            bVar8 = *(char *)(DAT_0e08ba4c + 0xd) - bVar8;
            if ((bVar8 == 0) || (bVar11 <= bVar8)) {
              thunk_FUN_0e088668(pbVar6,(int)&uStack00000008 + 2,bVar11);
              bVar8 = *pbVar3 + bVar11;
            }
            else {
              thunk_FUN_0e088668(pbVar6,(int)&uStack00000008 + 2);
              bVar8 = bVar8 + *pbVar3;
            }
            uVar4 = DAT_0e08ba50;
            *pbVar3 = bVar8;
            *pbVar7 = 0;
            *pbVar2 = 0;
            FUN_0e08b864(uVar4);
          }
          else {
            thunk_FUN_0e088668(pbVar6,(int)&uStack00000008 + 2,bVar11);
            *pbVar3 = *pbVar3 + bVar11;
            *pbVar7 = bVar1 + bVar11;
            *pbVar2 = bVar8 + bVar11;
          }
        }
      }
      bVar12 = bVar10 == 1;
      if (bVar12) {
        bVar10 = 0;
        *DAT_0e08ba54 = 0;
      }
      unaff_r10 = DAT_0e08ba5c;
      bVar1 = *unaff_r9;
      if (bVar12) {
        *unaff_r6 = bVar10;
      }
      bVar8 = *unaff_r6;
      if (bVar12) {
        *unaff_r10 = bVar10;
      }
      pbVar7 = unaff_r10 + bVar1 + 1;
      if (iVar5 < 0) break;
      thunk_FUN_0e088668(pbVar7,(int)&uStack00000008 + 2,bVar11);
      *unaff_r10 = *unaff_r10 + bVar11;
      *unaff_r9 = bVar1 + bVar11;
      *unaff_r6 = bVar11 + bVar8;
    }
    bVar8 = *(char *)(DAT_0e08ba4c + 0xd) - bVar8;
    if ((bVar8 == 0) || (bVar11 <= bVar8)) {
      thunk_FUN_0e088668(pbVar7,(int)&uStack00000008 + 2,bVar11);
      unaff_r5 = *unaff_r10 + bVar11;
    }
    else {
      thunk_FUN_0e088668(pbVar7,(int)&uStack00000008 + 2);
      unaff_r5 = bVar8 + *unaff_r10;
    }
  } while( true );
}

