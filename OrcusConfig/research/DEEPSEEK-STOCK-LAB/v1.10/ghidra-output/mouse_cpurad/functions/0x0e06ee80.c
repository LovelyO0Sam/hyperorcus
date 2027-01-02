
void FUN_0e06ee80(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  uint uVar7;
  int iVar8;
  uint uVar9;
  
  iVar2 = DAT_0e06ef70;
  uVar7 = 1;
  bVar1 = false;
  iVar8 = DAT_0e06ef6c;
  do {
    while( true ) {
      while( true ) {
        uVar4 = (uVar7 - 1 & 0xffff) >> 5;
        iVar3 = uVar4 << 2;
        uVar9 = uVar7 - 1 & 0x1f;
        if ((int)((*(uint *)(iVar2 + uVar4 * 4 + 8) >> uVar9) << 0x1f) < 0) break;
        uVar7 = uVar7 + 1;
        iVar8 = iVar8 + 0x800;
        if (uVar7 == 0x65) {
          return;
        }
      }
      if (uVar7 == 100) {
        return;
      }
      if ((*(uint *)(iVar2 + ((int)uVar7 >> 5) * 4 + 8) >> (uVar7 & 0x1f) & 1) == 0) break;
      uVar7 = uVar7 + 1;
      iVar8 = iVar8 + 0x800;
    }
    uVar4 = 0;
    do {
      iVar5 = uVar4 * 0x44 + iVar2;
      uVar6 = (uint)*(ushort *)(iVar5 + 0x19);
      if ((uVar6 == *(ushort *)(iVar8 + 0x800)) &&
         (uVar6 = *(uint *)(iVar8 + 0x802), uVar6 == *(uint *)(iVar5 + 0x1b))) {
        bVar1 = true;
        uVar4 = uVar4 & 0xffff;
        break;
      }
      uVar4 = uVar4 + 1;
    } while (uVar4 != 0x14);
    FUN_0e088668(DAT_0e06ef74,iVar8 + 0x800,0x800,uVar6,param_1,iVar3,param_3);
    iVar5 = (**(code **)(*(int *)(DAT_0e06ef78 + 8) + 4))(DAT_0e06ef78,iVar8,DAT_0e06ef74,0x800);
    if (iVar5 != 0) {
      return;
    }
    iVar5 = iVar2 + ((int)uVar7 >> 5) * 4;
    *(uint *)(iVar3 + iVar2 + 8) = *(uint *)(iVar3 + iVar2 + 8) & ~(1 << uVar9);
    *(uint *)(iVar5 + 8) = *(uint *)(iVar5 + 8) | 1 << (uVar7 & 0x1f);
    uVar7 = uVar7 + 1;
    if (bVar1) {
      *(int *)(uVar4 * 0x44 + iVar2 + 0x57) = iVar8;
    }
    iVar8 = iVar8 + 0x800;
  } while( true );
}

