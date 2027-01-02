
void FUN_0e083c24(int param_1,undefined4 param_2,undefined4 param_3,int param_4)

{
  byte bVar1;
  byte bVar2;
  byte bVar3;
  int iVar4;
  uint uVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  int iVar8;
  int iVar9;
  uint uVar10;
  undefined4 *puVar11;
  uint uVar12;
  uint *puVar13;
  int iVar14;
  byte bVar15;
  int iVar16;
  undefined4 *puVar17;
  int iVar18;
  int iVar19;
  int iVar20;
  ulonglong uVar21;
  
  do {
    iVar20 = *(int *)(param_1 + 4);
    iVar14 = *(int *)(iVar20 + 0x10);
    iVar18 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
    iVar19 = iVar18 + 0x90;
    uVar21 = FUN_0e085ec2(iVar19,0xffffffff,0,*(int *)(param_1 + 0x10),0xffffffff,0xffffffff,iVar14,
                          param_4);
    iVar4 = (int)uVar21;
    FUN_0e07d594(*(int *)(param_1 + 0x10) + 0x84,(int)(uVar21 >> 0x20),0xffffffff,0xffffffff);
    if (iVar4 << 0x1e < 0) {
      thunk_FUN_0e085eba(iVar19,2);
      if ((int)((uint)*(byte *)(iVar18 + 0x36a) << 0x1b) < 0) {
        uVar5 = 0;
      }
      else {
        uVar5 = FUN_0e08308c(iVar18 + 0xa8);
      }
      while (uVar5 != 0) {
        bVar1 = (byte)uVar5;
        bVar2 = (byte)(uVar5 >> 8);
        bVar3 = (byte)(uVar5 >> 0x10);
        bVar15 = (byte)(uVar5 >> 0x18);
        uVar10 = LZCOUNT((uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 | bVar1 >> 2 & 1
                                          ) << 1 | bVar1 >> 3 & 1) << 1 | bVar1 >> 4 & 1) << 1 |
                                       bVar1 >> 5 & 1) << 1 | bVar1 >> 6 & 1) << 1 | bVar1 >> 7) <<
                         0x18 | (uint)(byte)((((((((bVar2 & 1) << 1 | bVar2 >> 1 & 1) << 1 |
                                                 bVar2 >> 2 & 1) << 1 | bVar2 >> 3 & 1) << 1 |
                                               bVar2 >> 4 & 1) << 1 | bVar2 >> 5 & 1) << 1 |
                                             bVar2 >> 6 & 1) << 1 | bVar2 >> 7) << 0x10 |
                         (uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1
                                          ) << 1 | bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 |
                                       bVar3 >> 5 & 1) << 1 | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) <<
                         8 | (uint)(byte)((((((((bVar15 & 1) << 1 | bVar15 >> 1 & 1) << 1 |
                                              bVar15 >> 2 & 1) << 1 | bVar15 >> 3 & 1) << 1 |
                                            bVar15 >> 4 & 1) << 1 | bVar15 >> 5 & 1) << 1 |
                                          bVar15 >> 6 & 1) << 1 | bVar15 >> 7));
        uVar12 = uVar10;
        if (0xf < uVar10) {
          uVar12 = uVar10 - 0x10;
        }
        if (uVar10 < 0x10) {
          uVar12 = uVar12 | 0x80;
        }
        else {
          uVar12 = uVar12 & 0xff;
        }
        uVar5 = uVar5 & ~(1 << uVar10);
        uVar6 = FUN_0e0828ba(param_1,uVar12);
        iVar8 = FUN_0e0828cc();
        if (iVar8 == 0) {
          FUN_0e08353c(param_1,uVar6);
        }
      }
    }
    if (iVar4 << 0x1c < 0) {
      thunk_FUN_0e085eba(iVar19,8);
      if ((int)((uint)*(byte *)(iVar18 + 0x36a) << 0x1b) < 0) {
        uVar5 = 0;
      }
      else {
        uVar5 = FUN_0e08308c(iVar18 + 0xac);
      }
      while (uVar5 != 0) {
        bVar1 = (byte)uVar5;
        bVar2 = (byte)(uVar5 >> 8);
        bVar3 = (byte)(uVar5 >> 0x10);
        bVar15 = (byte)(uVar5 >> 0x18);
        uVar12 = LZCOUNT((uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 | bVar1 >> 2 & 1
                                          ) << 1 | bVar1 >> 3 & 1) << 1 | bVar1 >> 4 & 1) << 1 |
                                       bVar1 >> 5 & 1) << 1 | bVar1 >> 6 & 1) << 1 | bVar1 >> 7) <<
                         0x18 | (uint)(byte)((((((((bVar2 & 1) << 1 | bVar2 >> 1 & 1) << 1 |
                                                 bVar2 >> 2 & 1) << 1 | bVar2 >> 3 & 1) << 1 |
                                               bVar2 >> 4 & 1) << 1 | bVar2 >> 5 & 1) << 1 |
                                             bVar2 >> 6 & 1) << 1 | bVar2 >> 7) << 0x10 |
                         (uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1
                                          ) << 1 | bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 |
                                       bVar3 >> 5 & 1) << 1 | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) <<
                         8 | (uint)(byte)((((((((bVar15 & 1) << 1 | bVar15 >> 1 & 1) << 1 |
                                              bVar15 >> 2 & 1) << 1 | bVar15 >> 3 & 1) << 1 |
                                            bVar15 >> 4 & 1) << 1 | bVar15 >> 5 & 1) << 1 |
                                          bVar15 >> 6 & 1) << 1 | bVar15 >> 7));
        uVar5 = uVar5 & ~(1 << uVar12);
        if (uVar12 < 0x10) {
          iVar8 = FUN_0e0828ba(param_1,uVar12 | 0x80);
          iVar16 = thunk_FUN_0e085866();
          if (iVar16 == 0) {
            FUN_0e082968(param_1,7,0xffffff97);
          }
          else {
            if (*(short *)(iVar16 + 0x10) == 0) {
              if ((*(char *)(iVar8 + 0x18) != -0x80) || (iVar9 = FUN_0e082956(), iVar9 == 0)) {
                iVar16 = FUN_0e08290a(iVar8);
                FUN_0e0828d4(iVar8,0);
                if (*(char *)(iVar8 + 0x18) != -0x80) goto LAB_0e084006;
                iVar9 = FUN_0e082f42(param_1);
                if ((iVar9 != 0) || (iVar9 = FUN_0e082f50(param_1), iVar9 != 0)) {
                  FUN_0e082f0a(param_1,iVar16);
                }
                FUN_0e082f5e(param_1,iVar16);
                iVar9 = FUN_0e082f34(param_1);
                if (iVar9 != 0) {
                  FUN_0e083290(param_1,8);
                  FUN_0e075fbc(iVar16);
                }
                goto LAB_0e083f0e;
              }
              FUN_0e08295e(iVar16);
            }
            FUN_0e077964(param_1,iVar8,iVar16);
          }
        }
        else {
          iVar8 = FUN_0e0828ba(param_1,uVar12 - 0x10 & 0xff);
          param_4 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
          iVar16 = FUN_0e08290a();
          if (iVar16 != 0) {
            FUN_0e0828d4(iVar8,0);
            if (*(char *)(iVar8 + 0x18) == '\0') {
              iVar9 = FUN_0e082f34(param_1);
              if (iVar9 != 0) {
                FUN_0e082f0a(param_1,iVar16);
              }
              FUN_0e082f5e(param_1,iVar16);
              iVar9 = FUN_0e082f42(param_1);
              if (iVar9 != 0) {
                FUN_0e082e34(param_1,iVar16);
                *(byte *)(param_4 + 0x36b) = *(byte *)(param_4 + 0x36b) | 1;
              }
            }
            else {
LAB_0e084006:
              FUN_0e082980(param_1,iVar16,0);
            }
          }
        }
LAB_0e083f0e:
        iVar16 = FUN_0e0828cc(iVar8);
        if (iVar16 == 0) {
          FUN_0e08353c(param_1,iVar8);
        }
      }
    }
    if (iVar4 << 0x1d < 0) {
      thunk_FUN_0e085eba(iVar19,4);
      iVar16 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
      uVar6 = FUN_0e0828ba(param_1,0);
      uVar7 = FUN_0e0828ba(param_1,0x80);
      *(byte *)(iVar16 + 0x36b) = *(byte *)(iVar16 + 0x36b) & 0xfd;
      FUN_0e08396c(param_1,uVar7,0,1);
      *(uint *)(iVar16 + 0xac) = *(uint *)(iVar16 + 0xac) & 0xfffefffe;
      iVar8 = FUN_0e082912(uVar6);
      if (iVar8 != 0) {
        FUN_0e075fbc();
      }
      iVar8 = FUN_0e082912(uVar7);
      if (iVar8 != 0) {
        FUN_0e075fbc();
      }
      FUN_0e0828d4(uVar6,0);
      FUN_0e0828d4(uVar7,0);
      iVar8 = thunk_FUN_0e07788c(param_1,0,8);
      if (iVar8 != 0) {
        FUN_0e081490(iVar8 + 0xc,iVar16 + 0x370,8);
        FUN_0e082948(iVar8);
        FUN_0e082f5e(param_1,iVar8);
        iVar9 = FUN_0e082f18(param_1);
        if (iVar9 == 0) {
          iVar8 = FUN_0e082f26(param_1);
          if (iVar8 == 0) {
            FUN_0e0830bc(*(undefined4 *)(param_1 + 4));
            FUN_0e082ecc(param_1);
          }
          else {
            FUN_0e0830bc(*(undefined4 *)(param_1 + 4));
            FUN_0e082e80(param_1);
          }
          *(byte *)(iVar16 + 0x36b) = *(byte *)(iVar16 + 0x36b) | 1;
        }
        else {
          *(byte *)(iVar16 + 0x36b) = *(byte *)(iVar16 + 0x36b) & 0xfe;
          FUN_0e0830bc(*(undefined4 *)(param_1 + 4));
          iVar16 = FUN_0e083290(param_1,*(undefined2 *)(*(int *)(iVar8 + 0xc) + 6));
          if (iVar16 == -0xc) {
            FUN_0e082980(param_1,iVar8,0xfffffff4);
          }
        }
      }
    }
    if (iVar4 << 0x1b < 0) {
      thunk_FUN_0e085eba(iVar19,0x30);
      bVar15 = *(byte *)(iVar18 + 0x36a) & 0x10;
      if ((*(byte *)(iVar18 + 0x36a) & 0x10) == 0) {
        *(uint *)(iVar14 + 0x804) = *(uint *)(iVar14 + 0x804) | 1;
        FUN_0e08288c(param_1,bVar15);
        FUN_0e082968(param_1,2,bVar15);
        FUN_0e0831f8(2);
        *(uint *)(iVar14 + 0x804) = *(uint *)(iVar14 + 0x804) & 0xfffffffe;
      }
      else {
        (**(code **)(iVar20 + 0x24))(param_1);
        FUN_0e0837c2(param_1,1,0);
        (**(code **)(iVar20 + 0x20))(param_1);
      }
    }
    if (iVar4 << 0x1a < 0) {
      (**(code **)(iVar20 + 0x24))(param_1);
      iVar14 = thunk_FUN_0e085eba(iVar19,0x20);
      if (iVar14 << 0x1a < 0) {
        puVar17 = *(undefined4 **)(*(int *)(param_1 + 4) + 0x10);
        iVar14 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
        bVar15 = *(byte *)(iVar14 + 0x36e);
        *(undefined4 *)(iVar14 + 0xb0) = *puVar17;
        puVar11 = (undefined4 *)(iVar14 + 0xd0);
        *(undefined4 *)(iVar14 + 0xb4) = puVar17[2];
        *(undefined4 *)(iVar14 + 0xb8) = puVar17[3];
        *(undefined4 *)(iVar14 + 0xbc) = puVar17[6];
        *(undefined4 *)(iVar14 + 0xc0) = puVar17[9];
        *(undefined4 *)(iVar14 + 0xc4) = puVar17[10];
        *(undefined4 *)(iVar14 + 200) = puVar17[0xc];
        *(undefined4 *)(iVar14 + 0xcc) = puVar17[0x15];
        *(undefined4 *)(iVar14 + 0xd0) = puVar17[0x17];
        uVar5 = 0;
        while ((uVar5 + 1 & 0xff) < (uint)bVar15) {
          puVar11 = puVar11 + 1;
          *puVar11 = puVar17[uVar5 + 0x41];
          uVar5 = uVar5 + 1;
        }
        *(undefined4 *)(iVar14 + 0x110) = puVar17[0x200];
        uVar5 = *(uint *)(iVar14 + 0x2a8);
        *(undefined4 *)(iVar14 + 0x114) = puVar17[0x201];
        puVar13 = (uint *)(iVar14 + 0x124);
        *(undefined4 *)(iVar14 + 0x118) = puVar17[0x204];
        *(undefined4 *)(iVar14 + 0x11c) = puVar17[0x205];
        *(undefined4 *)(iVar14 + 0x120) = puVar17[0x207];
        iVar8 = 0;
        do {
          uVar12 = (3 << (iVar8 << 1 & 0xffU) & uVar5) >> (iVar8 << 1 & 0xffU);
          if (uVar12 < 2) {
            uVar10 = puVar17[(iVar8 + 0x48) * 8];
            if ((uVar10 & 0x10000) == 0) {
              uVar10 = uVar10 | 0x10000000;
            }
            else {
              uVar10 = uVar10 | 0x20000000;
            }
            *puVar13 = uVar10;
            puVar13[0x10] = puVar17[iVar8 * 8 + 0x244];
            puVar13[0x20] = puVar17[iVar8 * 8 + 0x245];
            if (uVar12 == 0) goto LAB_0e083e60;
          }
          else if (uVar12 == 2) {
LAB_0e083e60:
            uVar12 = puVar17[(iVar8 + 0x58) * 8];
            if ((int)(uVar12 << 0xf) < 0) {
              uVar12 = uVar12 | 0x20000000;
            }
            else {
              uVar12 = uVar12 | 0x10000000;
            }
            puVar13[0x30] = uVar12;
            puVar13[0x40] = puVar17[iVar8 * 8 + 0x2c4];
            puVar13[0x50] = puVar17[iVar8 * 8 + 0x2c5];
          }
          iVar8 = iVar8 + 1;
          puVar13 = puVar13 + 1;
        } while (iVar8 != 0x10);
        *(undefined4 *)(iVar14 + 0x2a4) = puVar17[0x380];
        puVar17[0x16] = puVar17[0x16] | 2;
        thunk_FUN_0e085400(1);
        puVar17[0x380] = puVar17[0x380] | 1;
        thunk_FUN_0e085400(1);
        puVar17[0x16] = puVar17[0x16] | 1;
        thunk_FUN_0e085400(1);
        puVar17[0x16] = puVar17[0x16] | 0x41500;
        thunk_FUN_0e085400(1);
        puVar17[0x16] = puVar17[0x16] | 8;
        thunk_FUN_0e085400(1);
        puVar17[0x16] = puVar17[0x16] | 0x20;
        FUN_0e0778e0(param_1);
        *(byte *)(iVar14 + 0x36a) = *(byte *)(iVar14 + 0x36a) | 0x10;
      }
      (**(code **)(iVar20 + 0x20))(param_1);
    }
    if ((uVar21 & 0xc0) != 0) {
      (**(code **)(iVar20 + 0x24))(param_1);
      uVar5 = thunk_FUN_0e085eba(iVar19,0xc0);
      if ((int)((uint)*(byte *)(iVar18 + 0x36a) << 0x1b) < 0) {
        FUN_0e0837c2(param_1,0,(uVar5 & 0x7f) >> 6);
      }
      (**(code **)(iVar20 + 0x20))(param_1);
    }
    if (iVar4 << 0x1f < 0) {
      thunk_FUN_0e085eba(iVar19,1);
      *(byte *)(iVar18 + 0x36b) = *(byte *)(iVar18 + 0x36b) & 0xfe;
    }
    FUN_0e07d684(*(int *)(param_1 + 0x10) + 0x84);
  } while( true );
}

