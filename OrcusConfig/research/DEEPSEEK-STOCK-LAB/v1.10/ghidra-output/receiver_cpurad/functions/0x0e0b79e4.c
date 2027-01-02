
int FUN_0e0b79e4(int param_1)

{
  bool bVar1;
  int iVar2;
  undefined2 *puVar3;
  undefined4 *puVar4;
  ushort uVar5;
  uint uVar6;
  int iVar7;
  int iVar8;
  uint uVar9;
  int iVar10;
  int iVar11;
  byte bVar12;
  uint uVar13;
  uint uVar14;
  
  iVar11 = *(int *)(param_1 + 4);
  iVar10 = *(int *)(iVar11 + 0x10);
  iVar2 = FUN_0e0b7988();
  if (iVar2 == 0) {
    iVar7 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
    iVar8 = *(int *)(*(int *)(param_1 + 4) + 0x10);
    iVar2 = FUN_0e0c06d8(param_1);
    if (iVar2 == 0) {
      *(byte *)(iVar7 + 0x36a) =
           *(byte *)(iVar7 + 0x36a) & 0xf7 | (*(uint *)(iVar8 + 0x40) <= DAT_0e0b7c48) << 3;
      *(undefined4 *)(iVar7 + 0x2a8) = *(undefined4 *)(iVar8 + 0x44);
      uVar14 = *(uint *)(iVar8 + 0x48);
      uVar6 = *(uint *)(iVar8 + 0x4c);
      uVar13 = *(uint *)(iVar8 + 0x50);
      if ((uVar13 & 0x2000000) == 0) {
        iVar2 = -0x86;
      }
      else {
        *(undefined4 *)(iVar8 + 0xc) = 0x40000000;
        FUN_0e0c0320(0x19);
        bVar12 = *(byte *)(iVar7 + 0x36a) & 0xfd;
        *(byte *)(iVar7 + 0x36a) = bVar12;
        if ((uVar14 & 0x80000) != 0) {
          *(byte *)(iVar7 + 0x36a) = bVar12 | 1;
        }
        *(char *)(iVar7 + 0x36c) = (char)((uVar13 & 0x7f) >> 6);
        *(char *)(iVar7 + 0x36d) = (char)((uVar14 & 0x3fff) >> 10) + '\x01';
        *(byte *)(iVar7 + 0x36e) = (((byte)(uVar13 >> 0x18) & 0x3f) >> 2) + 1;
        *(short *)(iVar7 + 0x344) = (short)(uVar6 >> 0x10);
        *(int *)(iVar7 + 0x2b0) = (1 << ((uVar6 & 0x7f) >> 4) + 4) + -1;
        if ((int)(uVar6 << 0x14) < 0) {
          *(byte *)(iVar7 + 0x36a) = *(byte *)(iVar7 + 0x36a) | 4;
        }
        *(int *)(iVar7 + 0x2ac) = (1 << (uVar6 & 0xf) + 0xb) + -1;
        if ((int)((uint)*(byte *)(iVar7 + 0x36a) << 0x1e) < 0) {
          uVar6 = *(uint *)(iVar8 + 8) | 0x20;
        }
        else {
          uVar6 = *(uint *)(iVar8 + 8) & 0xffffffdf;
        }
        *(uint *)(iVar8 + 8) = uVar6;
        uVar9 = (uVar14 & 0xff) >> 6;
        uVar6 = *(uint *)(iVar8 + 0x800) & 0xff7ffffc;
        if (uVar9 == 1) {
          uVar9 = 0x40000000;
          bVar1 = true;
        }
        else if (uVar9 - 2 < 2) {
          bVar1 = true;
          uVar9 = DAT_0e0b7c50;
        }
        else {
          bVar1 = false;
          uVar9 = DAT_0e0b7c4c;
          if ((uVar14 & 0x300) == 0) {
            uVar9 = 0x40000000;
          }
          uVar6 = uVar6 | 3;
        }
        bVar12 = 0;
        if ((uVar13 & 0xc000) != 0) {
          uVar9 = uVar9 | 8;
        }
        *(uint *)(iVar8 + 0xc) = uVar9;
        *(uint *)(iVar8 + 0x800) = uVar6;
        *(undefined1 *)(iVar7 + 0x36f) = 0;
        for (; (uint)bVar12 < (uint)*(byte *)(iVar7 + 0x36d); bVar12 = bVar12 + 1) {
          uVar6 = (uint)bVar12 << 1;
          if (((3 << (uVar6 & 0xff) & *(uint *)(iVar7 + 0x2a8)) >> (uVar6 & 0xff) & 0xfffffffd) == 0
             ) {
            puVar4 = (undefined4 *)FUN_0e0c026c(*(undefined4 *)(param_1 + 4));
            *puVar4 = 0x8000000;
            *(char *)(iVar7 + 0x36f) = *(char *)(iVar7 + 0x36f) + '\x01';
          }
        }
        bVar12 = *(byte *)(iVar7 + 0x36e);
        *(short *)(iVar7 + 0x348) = (short)((uint)*(undefined4 *)(iVar8 + 0x28) >> 0x10);
        puVar3 = (undefined2 *)(iVar7 + 0x348);
        uVar6 = 0;
        while ((uVar6 + 1 & 0xff) < (uint)bVar12) {
          puVar3 = puVar3 + 1;
          *puVar3 = (short)((uint)*(undefined4 *)
                                   (*(int *)(*(int *)(param_1 + 4) + 0x10) + (uVar6 + 0x40) * 4 + 4)
                           >> 0x10);
          uVar6 = uVar6 + 1;
        }
        uVar6 = *(uint *)(iVar8 + 0x24);
        *(short *)(iVar7 + 0x346) = (short)uVar6;
        if ((int)((uint)*(byte *)(iVar7 + 0x36a) << 0x1f) < 0) {
          if (bVar1) {
            iVar2 = 0x314;
          }
          else {
            iVar2 = 0x8f;
          }
          uVar6 = uVar6 & 0xffff;
          uVar13 = iVar2 + (uint)*(byte *)(iVar7 + 0x36f) * 2;
          if (uVar6 <= uVar13) {
            uVar13 = uVar6;
          }
          *(short *)(iVar7 + 0x346) = (short)uVar13;
          *(uint *)(iVar8 + 0x24) = uVar13;
          uVar5 = *(ushort *)(iVar7 + 0x348);
          if (0x1f < uVar5) {
            uVar5 = 0x20;
          }
          *(uint *)(iVar8 + 0x28) = CONCAT22(uVar5,*(undefined2 *)(iVar7 + 0x346));
        }
        iVar2 = FUN_0e0bfb8a(param_1,0,0,0x40,0);
        if ((iVar2 == 0) && (iVar2 = FUN_0e0bfb8a(param_1,0x80,0,0x40,0), iVar2 == 0)) {
          *(undefined4 *)(iVar8 + 0x18) = DAT_0e0b7c54;
          *(uint *)(iVar10 + 8) = *(uint *)(iVar10 + 8) | 1;
          (**(code **)(iVar11 + 0x20))(param_1);
          *(uint *)(iVar10 + 0x804) = *(uint *)(iVar10 + 0x804) & 0xfffffffd;
          iVar2 = 0;
        }
        else {
          iVar2 = -5;
        }
      }
    }
  }
  return iVar2;
}

