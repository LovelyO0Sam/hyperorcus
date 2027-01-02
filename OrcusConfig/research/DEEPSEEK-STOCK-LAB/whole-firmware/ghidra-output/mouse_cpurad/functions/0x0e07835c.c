
void FUN_0e07835c(void)

{
  byte bVar1;
  ushort uVar2;
  byte bVar3;
  ushort uVar4;
  int iVar5;
  int iVar6;
  uint *puVar7;
  uint uVar8;
  uint uVar9;
  int iVar10;
  uint uVar11;
  undefined1 *puVar12;
  int unaff_r4;
  uint uVar13;
  int iVar14;
  undefined4 uVar15;
  uint uVar16;
  undefined4 *puVar17;
  int iVar18;
  uint unaff_r11;
  int iVar19;
  bool bVar20;
  undefined8 uVar21;
  int in_stack_00000004;
  int in_stack_00000008;
  uint uStack0000000c;
  uint in_stack_00000014;
  undefined4 uStack0000002c;
  undefined4 in_stack_00000030;
  
  do {
    if ((unaff_r11 & 8) != 0) {
      *(undefined4 *)(in_stack_00000004 + 0x14) = 8;
      *(ushort *)(in_stack_00000008 + 0x368) =
           (ushort)((uint)*(undefined4 *)(in_stack_00000004 + 0x808) >> 8) & 0x3fff;
      in_stack_00000030 = 0;
      uStack0000002c = 5;
      (**(code **)(*(int *)(unaff_r4 + 0x10) + 0x98))();
    }
    if ((unaff_r11 & 0x1000) != 0) {
      *(undefined4 *)(in_stack_00000004 + 0x14) = 0x1000;
      FUN_0e0830be();
      thunk_FUN_0e085e4e(in_stack_00000008 + 0x90,0x20);
    }
    if ((unaff_r11 & 0x2000) != 0) {
      *(undefined4 *)(in_stack_00000004 + 0x14) = 0x2000;
      iVar5 = *(int *)(*(int *)(unaff_r4 + 0x10) + 0xac);
      *(byte *)(iVar5 + 0x36a) =
           (byte)((*(uint *)(*(int *)(*(int *)(unaff_r4 + 4) + 0x10) + 0x808) >> 1) << 6) | 0x20 |
           *(byte *)(iVar5 + 0x36a) & 0x1f;
      thunk_FUN_0e085e3c(iVar5 + 0x90,1);
      FUN_0e0828fc();
    }
    if ((int)unaff_r11 < 0) {
      *(undefined4 *)(in_stack_00000004 + 0x14) = 0x80000000;
      FUN_0e082820();
      FUN_0e0828fc();
      thunk_FUN_0e085e4e(in_stack_00000008 + 0x90,0x20);
    }
    if ((unaff_r11 & 0x40000) != 0) {
      iVar5 = *(int *)(*(int *)(unaff_r4 + 0x10) + 0xac);
      iVar14 = *(int *)(*(int *)(unaff_r4 + 4) + 0x10);
      uVar11 = *(uint *)(iVar14 + 0x810);
      for (uVar16 = *(uint *)(iVar14 + 0x818) & 0xffff; uVar16 != 0; uVar16 = uVar16 & ~uVar8) {
        bVar3 = (byte)uVar16;
        bVar1 = (byte)(uVar16 >> 8);
        iVar19 = LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1
                                          ) << 1 | bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 |
                                       bVar3 >> 5 & 1) << 1 | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) <<
                         0x18 | (uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 |
                                                 bVar1 >> 2 & 1) << 1 | bVar1 >> 3 & 1) << 1 |
                                               bVar1 >> 4 & 1) << 1 | bVar1 >> 5 & 1) << 1 |
                                             bVar1 >> 6 & 1) << 1 | bVar1 >> 7) << 0x10);
        iVar10 = iVar14 + iVar19 * 0x20;
        uVar13 = uVar11 & *(uint *)(iVar10 + 0x908);
        *(uint *)(iVar10 + 0x908) = uVar13;
        if ((uVar13 & 1) != 0) {
          iVar6 = *(int *)(*(int *)(unaff_r4 + 0x10) + 0xac);
          FUN_0e08284e();
          iVar10 = thunk_FUN_0e0857fa();
          if (iVar10 == 0) {
            FUN_0e0828fc();
          }
          else {
            FUN_0e08147e(iVar10 + 0xc,*(undefined4 *)(iVar6 + iVar19 * 4 + 0x2b4));
            if ((*(short *)(iVar10 + 0x10) == 0) || (iVar10 = FUN_0e07793c(), iVar10 != 0)) {
              FUN_0e0831b0(iVar6 + 0xac,iVar19);
              thunk_FUN_0e085e3c(iVar6 + 0x9c,1 << iVar19);
              thunk_FUN_0e085e3c(iVar6 + 0x90,8);
            }
          }
        }
        if ((uVar13 & 0x40) != 0) {
          iVar10 = iVar14 + iVar19 * 0x20;
          uVar8 = *(uint *)(iVar10 + 0x900);
          if (((int)(uVar8 << 0xe) < 0) &&
             ((iVar19 != 0 || (-1 < (int)((uint)*(byte *)(iVar5 + 0x36b) << 0x1e))))) {
            if ((int)uVar8 < 0) {
              *(uint *)(iVar10 + 0x900) = uVar8 & 0x7fffffff | 0x40000000;
            }
            else if ((int)((uint)(*(ushort *)(iVar5 + 0x338) >> iVar19) << 0x1f) < 0) {
              *(ushort *)(iVar5 + 0x338) = *(ushort *)(iVar5 + 0x338) & ~(ushort)(1 << iVar19);
            }
          }
        }
        uVar8 = 1 << iVar19;
        if ((uVar13 & 2) != 0) {
          uVar13 = *(uint *)(iVar14 + (iVar19 + 0x48) * 0x20);
          thunk_FUN_0e085e3c(iVar5 + 0x9c,uVar8);
          FUN_0e083094(*(undefined4 *)(unaff_r4 + 4),(uVar13 & 0x3ffffff) >> 0x16);
          if (((uVar13 & 0xfffff) >> 0x12 == 1) &&
             ((int)((uint)(*(ushort *)(iVar5 + 0x338) >> iVar19) << 0x1f) < 0)) {
            FUN_0e08284e();
            iVar10 = FUN_0e08289e();
            if (iVar10 != 0) {
              FUN_0e082914();
            }
            FUN_0e0834d0();
            *(ushort *)(iVar5 + 0x338) = *(ushort *)(iVar5 + 0x338) & ~(ushort)uVar8;
          }
        }
      }
      *(undefined4 *)(iVar14 + 0x14) = 0x40000;
    }
    if ((unaff_r11 & 0x10) != 0) {
      iVar5 = *(int *)(*(int *)(unaff_r4 + 4) + 0x10);
      uVar11 = *(uint *)(iVar5 + 0x20);
      uVar13 = (uVar11 & 0x7fff) >> 4;
      uVar16 = (uVar11 & 0x1fffff) >> 0x11;
      if (uVar16 == 2) {
        FUN_0e08284e();
        iVar5 = thunk_FUN_0e0857fa();
        iVar14 = *(int *)(*(int *)(unaff_r4 + 4) + 0x10);
        if (iVar5 == 0) {
          uVar16 = 0;
        }
        else {
          uVar16 = FUN_0e08148e(iVar5 + 0xc);
          if (uVar13 < uVar16) {
            uVar16 = uVar13;
          }
          else {
            uVar16 = FUN_0e08148e(iVar5 + 0xc);
          }
        }
        iVar10 = (uVar11 & 0xf) + 1;
        for (uVar11 = 0; uVar11 != uVar16 >> 2; uVar11 = uVar11 + 1) {
          FUN_0e08145a(iVar5 + 0xc,*(undefined4 *)(iVar14 + iVar10 * 0x1000));
        }
        if ((uVar16 & 3) != 0) {
          uVar11 = 0;
          uStack0000002c = *(undefined4 *)(iVar14 + iVar10 * 0x1000);
          puVar17 = &uStack0000002c;
          do {
            FUN_0e081436(iVar5 + 0xc,*(undefined1 *)puVar17);
            uVar11 = uVar11 + 1;
            puVar17 = (undefined4 *)((int)puVar17 + 1);
          } while ((uVar16 & 3) != uVar11);
        }
        if (uVar16 < uVar13) {
          for (uVar11 = 0; uVar11 != (uVar13 + 3) - uVar16 >> 2; uVar11 = uVar11 + 1) {
          }
        }
      }
      else if (uVar16 == 6) {
        uVar8 = 0;
        uVar16 = uVar13;
        if (7 < uVar13) {
          uVar16 = 8;
        }
        puVar12 = (undefined1 *)(*(int *)(*(int *)(unaff_r4 + 0x10) + 0xac) + 0x370);
        for (; uVar8 < uVar16; uVar8 = uVar8 + 4) {
          uVar15 = *(undefined4 *)(iVar5 + ((uVar11 & 0xf) + 1) * 0x1000);
          *puVar12 = (char)uVar15;
          puVar12[2] = (char)((uint)uVar15 >> 0x10);
          puVar12[1] = (char)((uint)uVar15 >> 8);
          puVar12[3] = (char)((uint)uVar15 >> 0x18);
          puVar12 = puVar12 + 4;
        }
        for (; uVar8 < uVar13; uVar8 = uVar8 + 4) {
        }
      }
    }
    if ((unaff_r11 & 0x80000) != 0) {
      iVar5 = *(int *)(*(int *)(unaff_r4 + 4) + 0x10);
      iVar14 = *(int *)(*(int *)(unaff_r4 + 0x10) + 0xac);
      uVar11 = *(uint *)(iVar5 + 0x814);
      for (uStack0000000c = *(uint *)(iVar5 + 0x818) >> 0x10; uStack0000000c != 0;
          uStack0000000c = uStack0000000c & ~(1 << iVar19)) {
        bVar1 = (byte)uStack0000000c;
        bVar3 = (byte)(uStack0000000c >> 8);
        iVar19 = LZCOUNT((uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 | bVar1 >> 2 & 1
                                          ) << 1 | bVar1 >> 3 & 1) << 1 | bVar1 >> 4 & 1) << 1 |
                                       bVar1 >> 5 & 1) << 1 | bVar1 >> 6 & 1) << 1 | bVar1 >> 7) <<
                         0x18 | (uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 |
                                                 bVar3 >> 2 & 1) << 1 | bVar3 >> 3 & 1) << 1 |
                                               bVar3 >> 4 & 1) << 1 | bVar3 >> 5 & 1) << 1 |
                                             bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x10);
        iVar10 = iVar5 + iVar19 * 0x20;
        uVar16 = *(uint *)(iVar10 + 0xb08) & uVar11;
        *(uint *)(iVar10 + 0xb08) = uVar16;
        if ((int)(uVar16 << 0x1c) < 0) {
          thunk_FUN_0e085e3c(iVar14 + 0x90,4);
        }
        if ((int)(uVar16 << 0x1a) < 0) {
          FUN_0e083050(*(undefined4 *)(unaff_r4 + 4));
        }
        if ((int)(uVar16 << 0x1f) < 0) {
          iVar10 = FUN_0e08284e();
          bVar1 = *(byte *)(iVar10 + 0x19);
          iVar18 = *(int *)(*(int *)(unaff_r4 + 0x10) + 0xac);
          uVar13 = *(uint *)(*(int *)(*(int *)(unaff_r4 + 4) + 0x10) + iVar19 * 0x20 + 0xb10);
          iVar6 = thunk_FUN_0e0857fa();
          if (iVar6 == 0) {
            FUN_0e0828fc();
          }
          else {
            uVar8 = *(uint *)(iVar18 + iVar19 * 4 + 0x2f4);
            uVar9 = (uVar8 & 0x7ffff) - (uVar13 & 0x7ffff);
            if ((bVar1 & 3) == 1) {
              uVar9 = (uVar13 & 0x7fffffff) >> 0x1d;
              iVar10 = ((uVar8 & 0x1fffffff) >> 0x13) - ((uVar13 & 0x1fffffff) >> 0x13);
              if (uVar9 == 1) {
                bVar20 = iVar10 == 3;
LAB_0e078934:
                if (bVar20) goto LAB_0e0788e2;
              }
              else {
                if (uVar9 == 2) {
                  bVar20 = iVar10 == 2;
                  goto LAB_0e078934;
                }
                if ((uVar9 == 0) && (iVar10 == 1)) goto LAB_0e0788e2;
              }
              FUN_0e081470(iVar6 + 0xc);
            }
            else if (((uVar9 != 0) &&
                     (uVar13 = *(ushort *)(iVar10 + 0x1a) & 0x7ff,
                     uVar9 == uVar13 * (uVar9 / uVar13))) &&
                    (iVar10 = FUN_0e08148e(iVar6 + 0xc), iVar10 != 0)) {
              FUN_0e077ba8();
              goto LAB_0e078854;
            }
LAB_0e0788e2:
            FUN_0e0831b0(iVar18 + 0xac,iVar19 + 0x10);
            thunk_FUN_0e085e3c(iVar18 + 0x9c,1 << iVar19 + 0x10);
            thunk_FUN_0e085e3c(iVar18 + 0x90,8);
          }
        }
LAB_0e078854:
        if ((((int)(uVar16 << 0x1e) < 0) &&
            (uVar16 = *(uint *)(iVar5 + (iVar19 + 0x58) * 0x20),
            thunk_FUN_0e085e3c(iVar14 + 0x9c,1 << iVar19 + 0x10), (uVar16 & 0xfffff) >> 0x12 == 1))
           && ((int)((uint)(*(ushort *)(iVar14 + 0x33a) >> iVar19) << 0x1f) < 0)) {
          FUN_0e08284e();
          iVar10 = FUN_0e08289e();
          if (iVar10 != 0) {
            FUN_0e082914();
          }
          FUN_0e0834d0();
          *(ushort *)(iVar14 + 0x33a) = *(ushort *)(iVar14 + 0x33a) & ~(ushort)(1 << iVar19);
        }
      }
      *(undefined4 *)(iVar5 + 0x14) = 0x80000;
    }
    if ((unaff_r11 & 0x100000) != 0) {
      uVar11 = 0;
      iVar14 = *(int *)(*(int *)(unaff_r4 + 4) + 0x10);
      iVar5 = *(int *)(*(int *)(unaff_r4 + 0x10) + 0xac);
      for (uVar16 = (uint)*(ushort *)(iVar5 + 0x334); uVar16 != 0; uVar16 = uVar16 & ~uVar13) {
        bVar3 = (byte)uVar16;
        bVar1 = (byte)(uVar16 >> 8);
        uVar13 = LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1
                                          ) << 1 | bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 |
                                       bVar3 >> 5 & 1) << 1 | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) <<
                         0x18 | (uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 |
                                                 bVar1 >> 2 & 1) << 1 | bVar1 >> 3 & 1) << 1 |
                                               bVar1 >> 4 & 1) << 1 | bVar1 >> 5 & 1) << 1 |
                                             bVar1 >> 6 & 1) << 1 | bVar1 >> 7) << 0x10);
        puVar7 = (uint *)FUN_0e0830aa(*(undefined4 *)(unaff_r4 + 4),uVar13 | 0x80);
        uVar13 = 1 << uVar13;
        if ((*puVar7 & 0x800c8000) == DAT_0e078a78) {
          FUN_0e08284e();
          FUN_0e083900();
          uVar11 = uVar11 | uVar13 & 0xffff;
        }
      }
      *(short *)(iVar5 + 0x338) = (short)uVar11;
      *(undefined4 *)(iVar14 + 0x14) = 0x100000;
    }
    if ((unaff_r11 & 0x200000) != 0) {
      uVar11 = 0;
      iVar5 = *(int *)(*(int *)(unaff_r4 + 4) + 0x10);
      iVar14 = *(int *)(*(int *)(unaff_r4 + 0x10) + 0xac);
      uVar2 = *(ushort *)(iVar14 + 0x368);
      for (uVar16 = (uint)*(ushort *)(iVar14 + 0x336); uVar16 != 0; uVar16 = uVar16 & ~uVar13) {
        bVar3 = (byte)uVar16;
        bVar1 = (byte)(uVar16 >> 8);
        uVar21 = FUN_0e0830aa(*(undefined4 *)(unaff_r4 + 4),
                              LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 |
                                                       bVar3 >> 2 & 1) << 1 | bVar3 >> 3 & 1) << 1 |
                                                     bVar3 >> 4 & 1) << 1 | bVar3 >> 5 & 1) << 1 |
                                                   bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x18 |
                                      (uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 |
                                                       bVar1 >> 2 & 1) << 1 | bVar1 >> 3 & 1) << 1 |
                                                     bVar1 >> 4 & 1) << 1 | bVar1 >> 5 & 1) << 1 |
                                                   bVar1 >> 6 & 1) << 1 | bVar1 >> 7) << 0x10));
        uVar13 = 1 << ((uint)((ulonglong)uVar21 >> 0x20) & 0xff);
        if (((uVar2 & 1) << 0x10 | 0x80048000) == (*(uint *)uVar21 & 0x800d8000)) {
          FUN_0e08284e();
          FUN_0e083900();
          uVar11 = uVar11 | uVar13 & 0xffff;
        }
      }
      *(short *)(iVar14 + 0x33a) = (short)uVar11;
      *(undefined4 *)(iVar5 + 0x14) = 0x200000;
    }
    if ((unaff_r11 & 0x80) != 0) {
      *(undefined4 *)(in_stack_00000004 + 0x14) = 0x80;
      iVar14 = *(int *)(*(int *)(unaff_r4 + 4) + 0x10);
      iVar5 = *(int *)(*(int *)(unaff_r4 + 0x10) + 0xac);
      uVar15 = 0;
      bVar20 = (bool)isCurrentModePrivileged();
      if (bVar20) {
        uVar15 = getBasePriority();
      }
      bVar20 = (bool)isCurrentModePrivileged();
      if ((bVar20) && (uVar11 = getBasePriority(), uVar11 == 0 || 0x60 < uVar11)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
LAB_0e078570:
      uVar2 = *(ushort *)(iVar5 + 0x33c);
      if (uVar2 != 0) {
        bVar3 = (byte)uVar2;
        bVar1 = (byte)(uVar2 >> 8);
        iVar10 = LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1
                                          ) << 1 | bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 |
                                       bVar3 >> 5 & 1) << 1 | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) <<
                         0x18 | (uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 |
                                                 bVar1 >> 2 & 1) << 1 | bVar1 >> 3 & 1) << 1 |
                                               bVar1 >> 4 & 1) << 1 | bVar1 >> 5 & 1) << 1 |
                                             bVar1 >> 6 & 1) << 1 | bVar1 >> 7) << 0x10);
        uVar4 = ~(ushort)(1 << iVar10);
        *(ushort *)(iVar5 + 0x33c) = uVar4 & uVar2;
        iVar19 = iVar14 + iVar10 * 0x20;
        uVar11 = *(uint *)(iVar19 + 0xb00);
        if (-1 < (int)uVar11) break;
        if (iVar10 != 0) {
          uVar11 = uVar11 | 0x40000000;
        }
        goto LAB_0e078a3a;
      }
      *(uint *)(iVar14 + 0x804) = *(uint *)(iVar14 + 0x804) | 0x400;
      bVar20 = (bool)isCurrentModePrivileged();
      if (bVar20) {
        setBasePriority(uVar15);
      }
      InstructionSynchronizationBarrier(0xf);
    }
    if ((unaff_r11 & 0x800) != 0) {
      *(undefined4 *)(in_stack_00000004 + 0x14) = 0x800;
      FUN_0e082820();
      FUN_0e0828fc();
      if (*(char *)(in_stack_00000008 + 0x36c) == '\x01') {
        thunk_FUN_0e085e3c(in_stack_00000008 + 0x90,0x20);
      }
    }
    unaff_r11 = in_stack_00000014 & *(uint *)(in_stack_00000004 + 0x14);
    if (unaff_r11 == 0) {
      *(undefined4 *)(DAT_0e0785cc + 0x100) = 0;
      return;
    }
  } while( true );
  if ((*(ushort *)(iVar5 + 0x33a) >> iVar10 & 1) != 0) {
    *(ushort *)(iVar5 + 0x33a) = *(ushort *)(iVar5 + 0x33a) & uVar4;
  }
  if ((int)((uint)(*(ushort *)(iVar5 + 0x33e) >> iVar10) << 0x1f) < 0) {
LAB_0e078a3a:
    if ((*(ushort *)(iVar5 + 0x33e) >> iVar10 & 1) == 0) {
      uVar11 = uVar11 | 0x8000000;
    }
    else {
      uVar11 = uVar11 | 0x200000;
      *(ushort *)(iVar5 + 0x33e) = uVar4 & *(ushort *)(iVar5 + 0x33e);
    }
    *(uint *)(iVar19 + 0xb00) = uVar11;
    if (iVar10 == 0) {
      thunk_FUN_0e085e3c(iVar5 + 0x9c,0x10000);
    }
  }
  goto LAB_0e078570;
}

