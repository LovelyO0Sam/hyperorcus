
void FUN_0e0782e4(int param_1)

{
  byte bVar1;
  ushort uVar2;
  byte bVar3;
  ushort uVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  uint *puVar8;
  uint uVar9;
  uint uVar10;
  int iVar11;
  int iVar12;
  int iVar13;
  uint uVar14;
  uint uVar15;
  undefined1 *puVar16;
  uint uVar17;
  int iVar18;
  undefined4 uVar19;
  uint uVar20;
  undefined4 *puVar21;
  int iVar22;
  uint uVar23;
  int iVar24;
  bool bVar25;
  undefined8 uVar26;
  uint uStack_54;
  undefined4 uStack_34;
  undefined4 uStack_30;
  int iStack_2c;
  
  iVar12 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  iVar13 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  if ((*(byte *)(iVar13 + 0x36a) & 0x10) == 0) {
    uVar14 = *(uint *)(iVar12 + 0x18);
    while (uVar23 = uVar14 & *(uint *)(iVar12 + 0x14), uVar23 != 0) {
      if ((uVar23 & 8) != 0) {
        *(undefined4 *)(iVar12 + 0x14) = 8;
        *(ushort *)(iVar13 + 0x368) = (ushort)((uint)*(undefined4 *)(iVar12 + 0x808) >> 8) & 0x3fff;
        uStack_30 = 0;
        uStack_34 = 5;
        iStack_2c = param_1;
        (**(code **)(*(int *)(param_1 + 0x10) + 0x98))(param_1,&uStack_34);
      }
      if ((uVar23 & 0x1000) != 0) {
        *(undefined4 *)(iVar12 + 0x14) = 0x1000;
        FUN_0e0830be(param_1);
        thunk_FUN_0e085e4e(iVar13 + 0x90,0x20);
      }
      if ((uVar23 & 0x2000) != 0) {
        *(undefined4 *)(iVar12 + 0x14) = 0x2000;
        iVar5 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
        *(byte *)(iVar5 + 0x36a) =
             (byte)((*(uint *)(*(int *)(*(int *)(param_1 + 4) + 0x10) + 0x808) >> 1) << 6) | 0x20 |
             *(byte *)(iVar5 + 0x36a) & 0x1f;
        thunk_FUN_0e085e3c(iVar5 + 0x90,1);
        FUN_0e0828fc(param_1,4,0);
      }
      if ((int)uVar23 < 0) {
        *(undefined4 *)(iVar12 + 0x14) = 0x80000000;
        FUN_0e082820(param_1,0);
        FUN_0e0828fc(param_1,2,0);
        thunk_FUN_0e085e4e(iVar13 + 0x90,0x20);
      }
      if ((uVar23 & 0x40000) != 0) {
        iVar5 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
        iVar18 = *(int *)(*(int *)(param_1 + 4) + 0x10);
        uVar15 = *(uint *)(iVar18 + 0x810);
        for (uVar20 = *(uint *)(iVar18 + 0x818) & 0xffff; uVar20 != 0; uVar20 = uVar20 & ~uVar10) {
          bVar3 = (byte)uVar20;
          bVar1 = (byte)(uVar20 >> 8);
          uVar17 = LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 |
                                            bVar3 >> 2 & 1) << 1 | bVar3 >> 3 & 1) << 1 |
                                          bVar3 >> 4 & 1) << 1 | bVar3 >> 5 & 1) << 1 |
                                        bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x18 |
                           (uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 |
                                            bVar1 >> 2 & 1) << 1 | bVar1 >> 3 & 1) << 1 |
                                          bVar1 >> 4 & 1) << 1 | bVar1 >> 5 & 1) << 1 |
                                        bVar1 >> 6 & 1) << 1 | bVar1 >> 7) << 0x10);
          iVar11 = iVar18 + uVar17 * 0x20;
          uVar9 = uVar15 & *(uint *)(iVar11 + 0x908);
          *(uint *)(iVar11 + 0x908) = uVar9;
          if ((uVar9 & 1) != 0) {
            iVar24 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
            uVar19 = FUN_0e08284e(param_1,uVar17 | 0x80);
            iVar11 = thunk_FUN_0e0857fa();
            if (iVar11 == 0) {
              FUN_0e0828fc(param_1,7,0xffffff97);
            }
            else {
              FUN_0e08147e(iVar11 + 0xc,*(undefined4 *)(iVar24 + uVar17 * 4 + 0x2b4));
              if ((*(short *)(iVar11 + 0x10) == 0) ||
                 (iVar11 = FUN_0e07793c(param_1,uVar19), iVar11 != 0)) {
                FUN_0e0831b0(iVar24 + 0xac,uVar17);
                thunk_FUN_0e085e3c(iVar24 + 0x9c,1 << uVar17);
                thunk_FUN_0e085e3c(iVar24 + 0x90,8);
              }
            }
          }
          if ((uVar9 & 0x40) != 0) {
            iVar11 = iVar18 + uVar17 * 0x20;
            uVar10 = *(uint *)(iVar11 + 0x900);
            if (((int)(uVar10 << 0xe) < 0) &&
               ((uVar17 != 0 || (-1 < (int)((uint)*(byte *)(iVar5 + 0x36b) << 0x1e))))) {
              if ((int)uVar10 < 0) {
                *(uint *)(iVar11 + 0x900) = uVar10 & 0x7fffffff | 0x40000000;
              }
              else if ((int)((uint)(*(ushort *)(iVar5 + 0x338) >> uVar17) << 0x1f) < 0) {
                *(ushort *)(iVar5 + 0x338) = *(ushort *)(iVar5 + 0x338) & ~(ushort)(1 << uVar17);
              }
            }
          }
          uVar10 = 1 << uVar17;
          if ((uVar9 & 2) != 0) {
            uVar9 = *(uint *)(iVar18 + (uVar17 + 0x48) * 0x20);
            thunk_FUN_0e085e3c(iVar5 + 0x9c,uVar10);
            FUN_0e083094(*(undefined4 *)(param_1 + 4),(uVar9 & 0x3ffffff) >> 0x16);
            if (((uVar9 & 0xfffff) >> 0x12 == 1) &&
               ((int)((uint)(*(ushort *)(iVar5 + 0x338) >> uVar17) << 0x1f) < 0)) {
              uVar19 = FUN_0e08284e(param_1,uVar17 | 0x80);
              iVar11 = FUN_0e08289e();
              if (iVar11 != 0) {
                FUN_0e082914(param_1,iVar11,0);
              }
              FUN_0e0834d0(param_1,uVar19);
              *(ushort *)(iVar5 + 0x338) = *(ushort *)(iVar5 + 0x338) & ~(ushort)uVar10;
            }
          }
        }
        *(undefined4 *)(iVar18 + 0x14) = 0x40000;
      }
      if ((uVar23 & 0x10) != 0) {
        iVar5 = *(int *)(*(int *)(param_1 + 4) + 0x10);
        uVar15 = *(uint *)(iVar5 + 0x20);
        uVar17 = uVar15 & 0xf;
        uVar20 = (uVar15 & 0x7fff) >> 4;
        uVar15 = (uVar15 & 0x1fffff) >> 0x11;
        if (uVar15 == 2) {
          FUN_0e08284e(param_1,uVar17);
          iVar5 = thunk_FUN_0e0857fa();
          iVar18 = *(int *)(*(int *)(param_1 + 4) + 0x10);
          if (iVar5 == 0) {
            uVar15 = 0;
          }
          else {
            uVar15 = FUN_0e08148e(iVar5 + 0xc);
            if (uVar20 < uVar15) {
              uVar15 = uVar20;
            }
            else {
              uVar15 = FUN_0e08148e(iVar5 + 0xc);
            }
          }
          for (uVar9 = 0; uVar9 != uVar15 >> 2; uVar9 = uVar9 + 1) {
            FUN_0e08145a(iVar5 + 0xc,*(undefined4 *)(iVar18 + (uVar17 + 1) * 0x1000));
          }
          if ((uVar15 & 3) != 0) {
            uVar9 = 0;
            uStack_34 = *(undefined4 *)(iVar18 + (uVar17 + 1) * 0x1000);
            puVar21 = &uStack_34;
            do {
              FUN_0e081436(iVar5 + 0xc,*(undefined1 *)puVar21);
              uVar9 = uVar9 + 1;
              puVar21 = (undefined4 *)((int)puVar21 + 1);
            } while ((uVar15 & 3) != uVar9);
          }
          if (uVar15 < uVar20) {
            for (uVar17 = 0; uVar17 != (uVar20 + 3) - uVar15 >> 2; uVar17 = uVar17 + 1) {
            }
          }
        }
        else if (uVar15 == 6) {
          uVar9 = 0;
          uVar15 = uVar20;
          if (7 < uVar20) {
            uVar15 = 8;
          }
          puVar16 = (undefined1 *)(*(int *)(*(int *)(param_1 + 0x10) + 0xac) + 0x370);
          for (; uVar9 < uVar15; uVar9 = uVar9 + 4) {
            uVar19 = *(undefined4 *)(iVar5 + (uVar17 + 1) * 0x1000);
            *puVar16 = (char)uVar19;
            puVar16[2] = (char)((uint)uVar19 >> 0x10);
            puVar16[1] = (char)((uint)uVar19 >> 8);
            puVar16[3] = (char)((uint)uVar19 >> 0x18);
            puVar16 = puVar16 + 4;
          }
          for (; uVar9 < uVar20; uVar9 = uVar9 + 4) {
          }
        }
      }
      if ((uVar23 & 0x80000) != 0) {
        iVar5 = *(int *)(*(int *)(param_1 + 4) + 0x10);
        iVar18 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
        uVar15 = *(uint *)(iVar5 + 0x814);
        for (uStack_54 = *(uint *)(iVar5 + 0x818) >> 0x10; uStack_54 != 0;
            uStack_54 = uStack_54 & ~(1 << iVar24)) {
          bVar1 = (byte)uStack_54;
          bVar3 = (byte)(uStack_54 >> 8);
          iVar24 = LZCOUNT((uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 |
                                            bVar1 >> 2 & 1) << 1 | bVar1 >> 3 & 1) << 1 |
                                          bVar1 >> 4 & 1) << 1 | bVar1 >> 5 & 1) << 1 |
                                        bVar1 >> 6 & 1) << 1 | bVar1 >> 7) << 0x18 |
                           (uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 |
                                            bVar3 >> 2 & 1) << 1 | bVar3 >> 3 & 1) << 1 |
                                          bVar3 >> 4 & 1) << 1 | bVar3 >> 5 & 1) << 1 |
                                        bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x10);
          iVar11 = iVar5 + iVar24 * 0x20;
          uVar20 = *(uint *)(iVar11 + 0xb08) & uVar15;
          *(uint *)(iVar11 + 0xb08) = uVar20;
          if ((int)(uVar20 << 0x1c) < 0) {
            thunk_FUN_0e085e3c(iVar18 + 0x90,4);
          }
          if ((int)(uVar20 << 0x1a) < 0) {
            FUN_0e083050(*(undefined4 *)(param_1 + 4));
          }
          if ((int)(uVar20 << 0x1f) < 0) {
            iVar11 = FUN_0e08284e(param_1,iVar24);
            bVar1 = *(byte *)(iVar11 + 0x19);
            iVar22 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
            uVar17 = *(uint *)(*(int *)(*(int *)(param_1 + 4) + 0x10) + iVar24 * 0x20 + 0xb10);
            iVar6 = thunk_FUN_0e0857fa();
            if (iVar6 == 0) {
              FUN_0e0828fc(param_1,7,0xffffff97);
            }
            else {
              uVar9 = *(uint *)(iVar22 + iVar24 * 4 + 0x2f4);
              uVar10 = (uVar9 & 0x7ffff) - (uVar17 & 0x7ffff);
              if ((bVar1 & 3) == 1) {
                uVar10 = (uVar17 & 0x7fffffff) >> 0x1d;
                iVar11 = ((uVar9 & 0x1fffffff) >> 0x13) - ((uVar17 & 0x1fffffff) >> 0x13);
                if (uVar10 == 1) {
                  bVar25 = iVar11 == 3;
LAB_0e078934:
                  if (bVar25) goto LAB_0e0788e2;
                }
                else {
                  if (uVar10 == 2) {
                    bVar25 = iVar11 == 2;
                    goto LAB_0e078934;
                  }
                  if ((uVar10 == 0) && (iVar11 == 1)) goto LAB_0e0788e2;
                }
                FUN_0e081470(iVar6 + 0xc);
              }
              else if (((uVar10 != 0) &&
                       (uVar17 = *(ushort *)(iVar11 + 0x1a) & 0x7ff,
                       uVar10 == uVar17 * (uVar10 / uVar17))) &&
                      (iVar7 = FUN_0e08148e(iVar6 + 0xc), iVar7 != 0)) {
                FUN_0e077ba8(param_1,iVar6,iVar11);
                goto LAB_0e078854;
              }
LAB_0e0788e2:
              FUN_0e0831b0(iVar22 + 0xac,iVar24 + 0x10);
              thunk_FUN_0e085e3c(iVar22 + 0x9c,1 << iVar24 + 0x10);
              thunk_FUN_0e085e3c(iVar22 + 0x90,8);
            }
          }
LAB_0e078854:
          if ((((int)(uVar20 << 0x1e) < 0) &&
              (uVar20 = *(uint *)(iVar5 + (iVar24 + 0x58) * 0x20),
              thunk_FUN_0e085e3c(iVar18 + 0x9c,1 << iVar24 + 0x10), (uVar20 & 0xfffff) >> 0x12 == 1)
              ) && ((int)((uint)(*(ushort *)(iVar18 + 0x33a) >> iVar24) << 0x1f) < 0)) {
            uVar19 = FUN_0e08284e(param_1,iVar24);
            iVar11 = FUN_0e08289e();
            if (iVar11 != 0) {
              FUN_0e082914(param_1,iVar11,0);
            }
            FUN_0e0834d0(param_1,uVar19);
            *(ushort *)(iVar18 + 0x33a) = *(ushort *)(iVar18 + 0x33a) & ~(ushort)(1 << iVar24);
          }
        }
        *(undefined4 *)(iVar5 + 0x14) = 0x80000;
      }
      if ((uVar23 & 0x100000) != 0) {
        uVar15 = 0;
        iVar18 = *(int *)(*(int *)(param_1 + 4) + 0x10);
        iVar5 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
        for (uVar20 = (uint)*(ushort *)(iVar5 + 0x334); uVar20 != 0; uVar20 = uVar20 & ~uVar17) {
          bVar3 = (byte)uVar20;
          bVar1 = (byte)(uVar20 >> 8);
          uVar17 = LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 |
                                            bVar3 >> 2 & 1) << 1 | bVar3 >> 3 & 1) << 1 |
                                          bVar3 >> 4 & 1) << 1 | bVar3 >> 5 & 1) << 1 |
                                        bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x18 |
                           (uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 |
                                            bVar1 >> 2 & 1) << 1 | bVar1 >> 3 & 1) << 1 |
                                          bVar1 >> 4 & 1) << 1 | bVar1 >> 5 & 1) << 1 |
                                        bVar1 >> 6 & 1) << 1 | bVar1 >> 7) << 0x10);
          puVar8 = (uint *)FUN_0e0830aa(*(undefined4 *)(param_1 + 4),uVar17 | 0x80);
          uVar17 = 1 << uVar17;
          if ((*puVar8 & 0x800c8000) == DAT_0e078a78) {
            uVar19 = FUN_0e08284e(param_1);
            FUN_0e083900(param_1,uVar19,0);
            uVar15 = uVar15 | uVar17 & 0xffff;
          }
        }
        *(short *)(iVar5 + 0x338) = (short)uVar15;
        *(undefined4 *)(iVar18 + 0x14) = 0x100000;
      }
      if ((uVar23 & 0x200000) != 0) {
        uVar15 = 0;
        iVar5 = *(int *)(*(int *)(param_1 + 4) + 0x10);
        iVar18 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
        uVar2 = *(ushort *)(iVar18 + 0x368);
        for (uVar20 = (uint)*(ushort *)(iVar18 + 0x336); uVar20 != 0; uVar20 = uVar20 & ~uVar17) {
          bVar3 = (byte)uVar20;
          bVar1 = (byte)(uVar20 >> 8);
          uVar26 = FUN_0e0830aa(*(undefined4 *)(param_1 + 4),
                                LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 |
                                                         bVar3 >> 2 & 1) << 1 | bVar3 >> 3 & 1) << 1
                                                       | bVar3 >> 4 & 1) << 1 | bVar3 >> 5 & 1) << 1
                                                     | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x18 |
                                        (uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 |
                                                         bVar1 >> 2 & 1) << 1 | bVar1 >> 3 & 1) << 1
                                                       | bVar1 >> 4 & 1) << 1 | bVar1 >> 5 & 1) << 1
                                                     | bVar1 >> 6 & 1) << 1 | bVar1 >> 7) << 0x10));
          uVar17 = 1 << ((uint)((ulonglong)uVar26 >> 0x20) & 0xff);
          if (((uVar2 & 1) << 0x10 | 0x80048000) == (*(uint *)uVar26 & 0x800d8000)) {
            uVar19 = FUN_0e08284e(param_1);
            FUN_0e083900(param_1,uVar19,0);
            uVar15 = uVar15 | uVar17 & 0xffff;
          }
        }
        *(short *)(iVar18 + 0x33a) = (short)uVar15;
        *(undefined4 *)(iVar5 + 0x14) = 0x200000;
      }
      if ((uVar23 & 0x80) != 0) {
        *(undefined4 *)(iVar12 + 0x14) = 0x80;
        iVar18 = *(int *)(*(int *)(param_1 + 4) + 0x10);
        iVar5 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
        uVar19 = 0;
        bVar25 = (bool)isCurrentModePrivileged();
        if (bVar25) {
          uVar19 = getBasePriority();
        }
        bVar25 = (bool)isCurrentModePrivileged();
        if ((bVar25) && (uVar15 = getBasePriority(), uVar15 == 0 || 0x60 < uVar15)) {
          setBasePriority(0x60);
        }
        InstructionSynchronizationBarrier(0xf);
LAB_0e078570:
        uVar2 = *(ushort *)(iVar5 + 0x33c);
        if (uVar2 != 0) {
          bVar3 = (byte)uVar2;
          bVar1 = (byte)(uVar2 >> 8);
          iVar11 = LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 |
                                            bVar3 >> 2 & 1) << 1 | bVar3 >> 3 & 1) << 1 |
                                          bVar3 >> 4 & 1) << 1 | bVar3 >> 5 & 1) << 1 |
                                        bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x18 |
                           (uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 |
                                            bVar1 >> 2 & 1) << 1 | bVar1 >> 3 & 1) << 1 |
                                          bVar1 >> 4 & 1) << 1 | bVar1 >> 5 & 1) << 1 |
                                        bVar1 >> 6 & 1) << 1 | bVar1 >> 7) << 0x10);
          uVar4 = ~(ushort)(1 << iVar11);
          *(ushort *)(iVar5 + 0x33c) = uVar4 & uVar2;
          iVar24 = iVar18 + iVar11 * 0x20;
          uVar15 = *(uint *)(iVar24 + 0xb00);
          if (-1 < (int)uVar15) goto code_r0x0e078a1a;
          if (iVar11 != 0) {
            uVar15 = uVar15 | 0x40000000;
          }
          goto LAB_0e078a3a;
        }
        *(uint *)(iVar18 + 0x804) = *(uint *)(iVar18 + 0x804) | 0x400;
        bVar25 = (bool)isCurrentModePrivileged();
        if (bVar25) {
          setBasePriority(uVar19);
        }
        InstructionSynchronizationBarrier(0xf);
      }
      if ((uVar23 & 0x800) != 0) {
        *(undefined4 *)(iVar12 + 0x14) = 0x800;
        FUN_0e082820(param_1,1);
        FUN_0e0828fc(param_1,3,0);
        if (*(char *)(iVar13 + 0x36c) == '\x01') {
          thunk_FUN_0e085e3c(iVar13 + 0x90,0x20);
        }
      }
    }
    *(undefined4 *)(DAT_0e0785cc + 0x100) = 0;
  }
  else {
    uVar14 = *(uint *)(iVar12 + 0x58);
    *(uint *)(iVar12 + 0x58) = uVar14;
    if (((uVar14 & 0x80) != 0) && ((uVar14 & 0x1fffff) >> 0x13 == 2)) {
      thunk_FUN_0e085e3c(iVar13 + 0x90,0x80);
    }
    if ((uVar14 & 0x200) != 0) {
      thunk_FUN_0e085e3c(iVar13 + 0x90,0x40);
    }
    *(undefined4 *)(DAT_0e0785cc + 0x100) = 0;
  }
  return;
code_r0x0e078a1a:
  if ((*(ushort *)(iVar5 + 0x33a) >> iVar11 & 1) != 0) {
    *(ushort *)(iVar5 + 0x33a) = *(ushort *)(iVar5 + 0x33a) & uVar4;
  }
  if ((int)((uint)(*(ushort *)(iVar5 + 0x33e) >> iVar11) << 0x1f) < 0) {
LAB_0e078a3a:
    if ((*(ushort *)(iVar5 + 0x33e) >> iVar11 & 1) == 0) {
      uVar15 = uVar15 | 0x8000000;
    }
    else {
      uVar15 = uVar15 | 0x200000;
      *(ushort *)(iVar5 + 0x33e) = uVar4 & *(ushort *)(iVar5 + 0x33e);
    }
    *(uint *)(iVar24 + 0xb00) = uVar15;
    if (iVar11 == 0) {
      thunk_FUN_0e085e3c(iVar5 + 0x9c,0x10000);
    }
  }
  goto LAB_0e078570;
}

